from __future__ import annotations # for forward references in <= Python 3.14
from datetime import datetime,UTC 
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)

    posts: Mapped[list[Post]] = relationship(back_populates="author", cascade="all, delete-orphan") # M:1

    image_file: Mapped[str | None] = mapped_column(String(200), nullable=True, default=None)
    @property
    def image_path(self) -> str:
        if self.image_file:
            return f"/media/profile/{self.image_file}"
        return "/media/profile/default.jpg"

class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(50), nullable=False)
    desc: Mapped[str] = mapped_column(Text, nullable=False)
    date_posted: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    author: Mapped[User] = relationship(back_populates="posts") # M:1


