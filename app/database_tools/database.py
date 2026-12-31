from sqlalchemy import BigInteger, String, Boolean, Integer, ForeignKey, Text, DateTime, UniqueConstraint
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
import os
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column , relationship
from typing import List
from fastapi import HTTPException
import datetime
from sqlalchemy import func
load_dotenv()

import ssl
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL")

ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

engine = create_async_engine(
    DATABASE_URL,
    connect_args={"ssl": ssl_context},
    pool_pre_ping=True,
    pool_recycle=3600,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

async def commit_or_rollback(db: AsyncSession):
    try:
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500, 
            detail=f"Деректер қорымен жұмыс кезінде қате орын алды: {str(e)}"
        )

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)

    user_name: Mapped[str] = mapped_column(String(100), nullable=False)

    is_admin: Mapped[bool] = mapped_column(Boolean, default=0)

    time_zone: Mapped[str] = mapped_column(String(50), default="Asia/Almaty")

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime,server_default=func.now()
    )

    folders: Mapped[list["Folder"]] = relationship(back_populates="user", cascade="all, delete-orphan")

class Folder(Base):
    __tablename__ = "folders"

    folder_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    folder_user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.user_id", ondelete="CASCADE"), index=True)

    folder_name: Mapped[str] = mapped_column(String(255), nullable=False)

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime,server_default=func.now()
    )

    folder_type: Mapped[str] = mapped_column(String(10), nullable=False, default="photo", server_default="photo")

    user: Mapped["User"] = relationship(back_populates="folders")

    photos: Mapped[list["Media"]] = relationship(back_populates="folder", cascade="all, delete-orphan")

    __table_args__ = (UniqueConstraint("folder_user_id", "folder_name"),)

class Media(Base):
    __tablename__ = "media"

    media_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    folder_id: Mapped[int] = mapped_column(ForeignKey("folders.folder_id", ondelete="CASCADE"), index=True)

    file_id: Mapped[str] = mapped_column(String(255),nullable=False, index=True, unique=True)

    file_url: Mapped[str] = mapped_column(String(500),nullable=False)

    original_file_name: Mapped[str] = mapped_column(String(255), nullable=False)

    content_type: Mapped[str] = mapped_column(String(100), nullable=False)

    media_type: Mapped[str] = mapped_column(String(10), nullable=False, default="photo", server_default="photo")

    file_size: Mapped[int] = mapped_column(Integer, nullable=False)

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime,server_default=func.now()
    )

    folder: Mapped["Folder"] = relationship(back_populates="media")

    __table_args__ = (UniqueConstraint("folder_id", "file_id"),)



