from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base
from pydantic import BaseModel
from typing import Optional

class Post(Base):
    __tablename__ = "posts"

    post_id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=True)
    text = Column(Text, nullable=True)
    url = Column(String, nullable=True)
    subreddit = Column(String, nullable=True)
    author = Column(String, nullable=True)
    created_utc = Column(DateTime)
    scraped_at = Column(DateTime, default=datetime.utcnow)

class Comment(Base):
    __tablename__ = "comments"

    comment_id = Column(String, primary_key=True, index=True)
    post_id = Column(String, ForeignKey("posts.post_id"), index=True)
    text = Column(Text, nullable=True)
    author = Column(String, nullable=True)
    created_utc = Column(DateTime)
    scraped_at = Column(DateTime, default=datetime.utcnow)

    post = relationship("Post")

# Pydantic Models for Input Validation
class PostInput(BaseModel):
    post_id: str
    title: Optional[str] = None
    text: Optional[str] = None
    url: Optional[str] = None
    subreddit: Optional[str] = None
    author: Optional[str] = None
    created_utc: Optional[datetime] = None

class CommentInput(BaseModel):
    comment_id: str
    post_id: str
    text: Optional[str] = None
    author: Optional[str] = None
    created_utc: Optional[datetime] = None
