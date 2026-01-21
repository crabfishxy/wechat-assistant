# -*- coding: utf-8 -*-
"""
数据模型定义
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, BigInteger, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    """用户信息表"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    openid = Column(String(128), unique=True, nullable=False, index=True)
    nickname = Column(String(255))
    subscribe_status = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    records = relationship("Record", back_populates="user", cascade="all, delete-orphan")
    images = relationship("Image", back_populates="user", cascade="all, delete-orphan")


class Record(Base):
    """记录表（日期+类型）"""
    __tablename__ = "records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    record_date = Column(Date, nullable=False, index=True)
    record_type = Column(String(50), nullable=False, index=True)
    status = Column(String(20), default="pending", index=True)  # pending, completed, timeout
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)

    # 关系
    user = relationship("User", back_populates="records")
    images = relationship("Image", back_populates="record", cascade="all, delete-orphan")


class Image(Base):
    """图片存储表"""
    __tablename__ = "images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    record_id = Column(Integer, ForeignKey("records.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    minio_bucket = Column(String(100), nullable=False)
    minio_object_name = Column(String(500), nullable=False)
    file_size = Column(BigInteger)
    wechat_media_id = Column(String(128), index=True)
    upload_time = Column(DateTime, default=datetime.utcnow)

    # 关系
    record = relationship("Record", back_populates="images")
    user = relationship("User", back_populates="images")
