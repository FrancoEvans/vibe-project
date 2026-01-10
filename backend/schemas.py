from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class PostCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=280)
    scheduled_time: datetime


class PostResponse(BaseModel):
    id: int
    user_id: int
    content: str
    scheduled_time: datetime
    status: str
    created_at: datetime
    published_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    id: int
    twitter_username: str
    created_at: datetime

    class Config:
        from_attributes = True
