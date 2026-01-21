# -*- coding: utf-8 -*-
"""
微信公众号配置文件
请在公众号后台开发者基本配置中获取以下信息
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 公众号配置
WECHAT_TOKEN = os.getenv("WECHAT_TOKEN", "your_token_here")
WECHAT_APPID = os.getenv("WECHAT_APPID", "your_appid_here")
WECHAT_SECRET = os.getenv("WECHAT_SECRET", "your_secret_here")

# 服务器配置
SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8080"))

# 数据库配置
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://wechat:wechat123@localhost:5432/wechat_assistant")

# Redis 配置
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# MinIO 配置
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin123")
MINIO_SECURE = os.getenv("MINIO_SECURE", "False").lower() == "true"
MINIO_BUCKET_NAME = os.getenv("MINIO_BUCKET_NAME", "wechat-images")
