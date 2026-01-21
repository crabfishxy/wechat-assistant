# -*- coding: utf-8 -*-
"""
数据库服务
提供数据库操作接口
"""
from datetime import datetime, date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.models import Base, User, Record, Image
import config


class DatabaseService:
    """数据库服务"""

    def __init__(self):
        """初始化数据库连接"""
        self.engine = create_engine(config.DATABASE_URL, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)

    def create_tables(self):
        """创建所有表"""
        Base.metadata.create_all(self.engine)

    def get_session(self) -> Session:
        """获取数据库会话"""
        return self.SessionLocal()

    def get_or_create_user(self, openid, nickname=None) -> User:
        """
        获取或创建用户

        Args:
            openid: 用户 OpenID
            nickname: 用户昵称（可选）

        Returns:
            User: 用户对象
        """
        session = self.get_session()
        try:
            user = session.query(User).filter(User.openid == openid).first()
            if not user:
                user = User(openid=openid, nickname=nickname)
                session.add(user)
                session.commit()
                session.refresh(user)
            elif nickname:
                user.nickname = nickname
                user.updated_at = datetime.utcnow()
                session.commit()
            return user
        finally:
            session.close()

    def create_record(self, user_id: int, record_date: date, record_type: str) -> Record:
        """
        创建记录

        Args:
            user_id: 用户 ID
            record_date: 记录日期
            record_type: 记录类型

        Returns:
            Record: 记录对象
        """
        session = self.get_session()
        try:
            record = Record(
                user_id=user_id,
                record_date=record_date,
                record_type=record_type,
                status="pending"
            )
            session.add(record)
            session.commit()
            session.refresh(record)
            return record
        finally:
            session.close()

    def save_image(self, record_id: int, user_id: int, minio_bucket: str,
                   minio_object_name: str, file_size: int, wechat_media_id: str) -> Image:
        """
        保存图片信息

        Args:
            record_id: 记录 ID
            user_id: 用户 ID
            minio_bucket: MinIO 存储桶
            minio_object_name: MinIO 对象名称
            file_size: 文件大小
            wechat_media_id: 微信媒体 ID

        Returns:
            Image: 图片对象
        """
        session = self.get_session()
        try:
            image = Image(
                record_id=record_id,
                user_id=user_id,
                minio_bucket=minio_bucket,
                minio_object_name=minio_object_name,
                file_size=file_size,
                wechat_media_id=wechat_media_id
            )
            session.add(image)
            session.commit()
            session.refresh(image)
            return image
        finally:
            session.close()

    def update_record_status(self, record_id: int, status: str):
        """
        更新记录状态

        Args:
            record_id: 记录 ID
            status: 状态 (pending, completed, timeout)
        """
        session = self.get_session()
        try:
            record = session.query(Record).filter(Record.id == record_id).first()
            if record:
                record.status = status
                if status == "completed":
                    record.completed_at = datetime.utcnow()
                session.commit()
        finally:
            session.close()
