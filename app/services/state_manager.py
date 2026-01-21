# -*- coding: utf-8 -*-
"""
Redis 状态管理服务
用于管理用户等待图片的状态
"""
import re
import json
import redis
from datetime import datetime
import config


class StateManager:
    """Redis 状态管理器"""

    # 等待状态过期时间（秒）
    WAITING_TIMEOUT = 60

    def __init__(self):
        """初始化 Redis 连接"""
        self.redis = redis.from_url(config.REDIS_URL, decode_responses=True)

    def set_waiting_state(self, openid, record_id, date_str, record_type):
        """
        设置用户等待状态

        Args:
            openid: 用户 OpenID
            record_id: 记录 ID
            date_str: 日期字符串 (YYYYMMDD)
            record_type: 类型名称
        """
        key = f"wechat:waiting:{openid}"
        state_data = {
            "record_id": record_id,
            "date": date_str,
            "type": record_type,
            "created_at": str(datetime.utcnow().timestamp())
        }
        # 设置状态并自动过期
        self.redis.hset(key, mapping=state_data)
        self.redis.expire(key, self.WAITING_TIMEOUT)

    def get_waiting_state(self, openid):
        """
        获取用户等待状态

        Args:
            openid: 用户 OpenID

        Returns:
            dict: 状态数据，如果不存在返回 None
        """
        key = f"wechat:waiting:{openid}"
        data = self.redis.hgetall(key)
        if data:
            # 转换 record_id 为整数
            data["record_id"] = int(data.get("record_id", 0))
            return data
        return None

    def clear_waiting_state(self, openid):
        """
        清除用户等待状态

        Args:
            openid: 用户 OpenID
        """
        key = f"wechat:waiting:{openid}"
        self.redis.delete(key)

    def is_valid_format(self, content):
        """
        验证消息格式: YYYYMMDD类型

        Args:
            content: 消息内容

        Returns:
            tuple: (是否有效, 日期字符串, 类型)
        """
        # 正则匹配：8位数字 + 中文类型
        pattern = r'^(\d{8})([\u4e00-\u9fa5]+)$'
        match = re.match(pattern, content)

        if not match:
            return False, None, None

        date_str, record_type = match.groups()

        # 验证日期有效性
        try:
            datetime.strptime(date_str, '%Y%m%d')
            return True, date_str, record_type
        except ValueError:
            return False, None, None

    def __del__(self):
        """关闭 Redis 连接"""
        if hasattr(self, 'redis'):
            self.redis.close()
