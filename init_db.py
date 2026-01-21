# -*- coding: utf-8 -*-
"""
数据库初始化脚本
创建所有数据库表
"""
from app.services.database_service import DatabaseService
from app.models import User, Record, Image


def init_database():
    """初始化数据库表"""
    print("开始初始化数据库...")

    db_service = DatabaseService()

    try:
        # 创建所有表
        db_service.create_tables()
        print("数据库表创建成功！")

        # 显示创建的表
        print("\n已创建的表：")
        print("- users (用户信息表)")
        print("- records (记录表)")
        print("- images (图片存储表)")

    except Exception as e:
        print(f"数据库初始化失败: {e}")
        raise


if __name__ == "__main__":
    init_database()
