from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import uvicorn
from datetime import datetime, timedelta
from jose import jwt, JWTError
from typing import List
from pydantic import BaseModel

from database import engine, get_db, Base
from models import User, ScheduledPost
from schemas import PostCreate, PostResponse, UserResponse
from twitter_service import TwitterService
from scheduler import start_scheduler

# Crear tablas
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Social Scheduler API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://expert-space-yodel-p47rp4vwr5qc6wvx-5173.app.github.dev"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
security = HTTPBearer()

# Configuración JWT
SECRET_KEY = "tu-secret-key-super-segura-cambiar-en-produccion"
ALGORITHM = "HS256"

# Iniciar scheduler
start_scheduler()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Token inválido")
        
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(status_code=401, detail="Usuario no encontrado")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expirado")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

@app.get("/")
def root():
    return {"message": "Social Scheduler API", "status": "running"}

class LoginRequest(BaseModel):
    twitter_username: str
    twitter_token: str
    twitter_secret: str

@app.post("/auth/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    twitter_username = body.twitter_username
    twitter_token = body.twitter_token
    twitter_secret = body.twitter_secret

    user = db.query(User).filter(User.twitter_username == twitter_username).first()
    if not user:
        user = User(
            twitter_username=twitter_username,
            twitter_token=twitter_token,
            twitter_secret=twitter_secret
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        user.twitter_token = twitter_token
        user.twitter_secret = twitter_secret
        db.commit()

    token_data = {"sub": str(user.id)}
    token = jwt.encode(token_data, SECRET_KEY, algorithm=ALGORITHM)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user.id, "username": user.twitter_username}
    }


@app.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@app.post("/posts", response_model=PostResponse)
def create_post(post: PostCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if len(post.content) > 280:
        raise HTTPException(status_code=400, detail="El tweet no puede exceder 280 caracteres")
    
    scheduled_post = ScheduledPost(
        user_id=current_user.id,
        content=post.content,
        scheduled_time=post.scheduled_time,
        status="pending"
    )
    db.add(scheduled_post)
    db.commit()
    db.refresh(scheduled_post)
    
    return scheduled_post

@app.get("/posts", response_model=List[PostResponse])
def get_posts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    posts = db.query(ScheduledPost).filter(ScheduledPost.user_id == current_user.id).order_by(ScheduledPost.scheduled_time.desc()).all()
    return posts

@app.delete("/posts/{post_id}")
def delete_post(post_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    post = db.query(ScheduledPost).filter(ScheduledPost.id == post_id, ScheduledPost.user_id == current_user.id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post no encontrado")
    
    if post.status == "published":
        raise HTTPException(status_code=400, detail="No puedes eliminar un post ya publicado")
    
    db.delete(post)
    db.commit()
    return {"message": "Post eliminado"}

@app.post("/posts/{post_id}/publish")
def publish_now(post_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    post = db.query(ScheduledPost).filter(ScheduledPost.id == post_id, ScheduledPost.user_id == current_user.id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post no encontrado")
    
    if post.status == "published":
        raise HTTPException(status_code=400, detail="Post ya fue publicado")
    
    twitter_service = TwitterService()
    success = twitter_service.publish_tweet(current_user, post.content)
    
    if success:
        post.status = "published"
        post.published_at = datetime.utcnow()
        db.commit()
        return {"message": "Post publicado exitosamente"}
    else:
        post.status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail="Error al publicar el tweet")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)