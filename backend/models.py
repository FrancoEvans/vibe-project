from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    twitter_username = Column(String(100), unique=True, index=True, nullable=False)
    twitter_token = Column(String(255), nullable=True)
    twitter_secret = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    posts = relationship("ScheduledPost", back_populates="user")


class ScheduledPost(Base):
    __tablename__ = "scheduled_posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    content = Column(Text, nullable=False)
    scheduled_time = Column(DateTime, nullable=False)

    status = Column(String(20), default="pending", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    published_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="posts")
