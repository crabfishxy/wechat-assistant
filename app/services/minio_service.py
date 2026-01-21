# -*- coding: utf-8 -*-
"""
MinIO 文件存储服务
"""
import os
import uuid
import io
import requests
from minio import Minio
from minio.error import S3Error
import config


class MinIOService:
    """MinIO 存储服务"""

    def __init__(self):
        """初始化 MinIO 客户端"""
        self.client = Minio(
            config.MINIO_ENDPOINT,
            access_key=config.MINIO_ACCESS_KEY,
            secret_key=config.MINIO_SECRET_KEY,
            secure=config.MINIO_SECURE
        )
        self.bucket_name = config.MINIO_BUCKET_NAME
        self._ensure_bucket_exists()

    def _ensure_bucket_exists(self):
        """确保存储桶存在"""
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
        except S3Error as e:
            print(f"MinIO bucket error: {e}")

    def upload_from_url(self, url, object_name):
        """
        从 URL 下载文件并上传到 MinIO

        Args:
            url: 文件 URL
            object_name: MinIO 对象名称

        Returns:
            dict: 包含 bucket 和 object_name 的字典
        """
        try:
            # 从 URL 下载文件
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # 上传到 MinIO
            data_stream = io.BytesIO(response.content)
            self.client.put_object(
                self.bucket_name,
                object_name,
                data=data_stream,
                length=len(response.content),
                content_type=response.headers.get('Content-Type', 'image/jpeg')
            )

            return {
                "bucket": self.bucket_name,
                "object_name": object_name,
                "size": len(response.content)
            }
        except Exception as e:
            print(f"Upload error: {e}")
            raise

    def generate_object_name(self, openid, record_id):
        """
        生成 MinIO 对象名称

        Args:
            openid: 用户 OpenID
            record_id: 记录 ID

        Returns:
            str: 对象名称
        """
        timestamp = int(uuid.uuid4().time_low)
        # 格式: {openid}/{record_id}_{timestamp}.jpg
        return f"{openid}/{record_id}_{timestamp}.jpg"
