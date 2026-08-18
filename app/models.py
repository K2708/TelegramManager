from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.database import Base


class TelegramAccount(Base):
    __tablename__ = "telegram_accounts"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, nullable=False)
    session_name = Column(String, unique=True, nullable=False)
    status = Column(String, default="Disconnected")
    created_at = Column(DateTime, default=datetime.utcnow)


class Log(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, nullable=True)
    action = Column(String, nullable=False)
    status = Column(String, default="Success")
    created_at = Column(DateTime, default=datetime.utcnow)


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, nullable=True)
    group_link = Column(String)
    message = Column(String)
    status = Column(String, default="Pending")
    created_at = Column(DateTime, default=datetime.utcnow)


class TelegramGroup(Base):
    __tablename__ = "telegram_groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    username = Column(String, unique=True)
    link = Column(String)
    members = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)