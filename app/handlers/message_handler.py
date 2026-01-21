# -*- coding: utf-8 -*-
"""
微信消息处理器
处理文本消息和图片消息
"""
import hashlib
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from app.services.state_manager import StateManager
from app.services.minio_service import MinIOService
from app.services.database_service import DatabaseService


class WeChatMessageHandler:
    """微信消息处理器"""

    def __init__(self):
        """初始化处理器和服务"""
        self.state_manager = StateManager()
        self.minio_service = MinIOService()
        self.db_service = DatabaseService()

    @staticmethod
    def verify(signature, timestamp, nonce, token):
        """
        验证微信服务器签名

        Args:
            signature: 微信加密签名
            timestamp: 时间戳
            nonce: 随机数
            token: 开发者填写的token

        Returns:
            bool: 验证是否成功
        """
        params = sorted([token, timestamp, nonce])
        sha1 = hashlib.sha1()
        sha1.update("".join(params).encode("utf-8"))
        hashcode = sha1.hexdigest()
        return hashcode == signature

    @staticmethod
    def parse_xml(xml_data):
        """
        解析微信XML消息

        Args:
            xml_data: XML格式的消息数据

        Returns:
            dict: 解析后的消息字典
        """
        root = ET.fromstring(xml_data)
        msg = {}
        for child in root:
            msg[child.tag] = child.text
        return msg

    @staticmethod
    def create_text_msg(to_user, from_user, content):
        """
        创建文本消息XML

        Args:
            to_user: 接收方账号
            from_user: 开发者微信号
            content: 回复的消息内容

        Returns:
            str: XML格式的文本消息
        """
        create_time = int(time.time())
        xml = f"""
        <xml>
        <ToUserName><![CDATA[{to_user}]]></ToUserName>
        <FromUserName><![CDATA[{from_user}]]></FromUserName>
        <CreateTime>{create_time}</CreateTime>
        <MsgType><![CDATA[text]]></MsgType>
        <Content><![CDATA[{content}]]></Content>
        </xml>
        """
        return xml.strip()

    def handle_text_msg(self, msg):
        """
        处理文本消息
        验证格式 YYYYMMDD类型，创建记录并设置等待状态

        Args:
            msg: 解析后的消息字典

        Returns:
            str: 回复的XML消息
        """
        content = msg.get("Content", "")
        openid = msg.get("FromUserName", "")
        to_user = msg.get("ToUserName", "")

        # 验证格式
        is_valid, date_str, record_type = self.state_manager.is_valid_format(content)

        if not is_valid:
            return self.create_text_msg(openid, to_user, "格式错误，请发送YYYYMMDD类型，例如：20240120收据")

        # 转换日期字符串为日期对象
        try:
            record_date = datetime.strptime(date_str, '%Y%m%d').date()
        except ValueError:
            return self.create_text_msg(openid, to_user, "日期无效，请检查格式")

        # 获取或创建用户
        user = self.db_service.get_or_create_user(openid)

        # 创建记录
        record = self.db_service.create_record(user.id, record_date, record_type)

        # 设置等待状态
        self.state_manager.set_waiting_state(openid, record.id, date_str, record_type)

        return self.create_text_msg(openid, to_user, f"已记录：{date_str} {record_type}，请在1分钟内发送图片")

    def handle_image_msg(self, msg):
        """
        处理图片消息
        检查等待状态，下载图片并上传到MinIO，保存记录

        Args:
            msg: 解析后的消息字典

        Returns:
            str: 回复的XML消息
        """
        openid = msg.get("FromUserName", "")
        to_user = msg.get("ToUserName", "")
        pic_url = msg.get("PicUrl", "")
        media_id = msg.get("MediaId", "")

        # 检查等待状态
        waiting_state = self.state_manager.get_waiting_state(openid)

        if not waiting_state:
            return self.create_text_msg(openid, to_user, "请先发送日期+类型")

        record_id = waiting_state["record_id"]

        # 获取用户
        session = self.db_service.get_session()
        try:
            from app.models import User, Record
            user = session.query(User).filter(User.openid == openid).first()
            if not user:
                return self.create_text_msg(openid, to_user, "用户信息异常")

            # 生成对象名称并上传
            object_name = self.minio_service.generate_object_name(openid, record_id)

            try:
                upload_result = self.minio_service.upload_from_url(pic_url, object_name)

                # 保存图片信息
                self.db_service.save_image(
                    record_id=record_id,
                    user_id=user.id,
                    minio_bucket=upload_result["bucket"],
                    minio_object_name=upload_result["object_name"],
                    file_size=upload_result["size"],
                    wechat_media_id=media_id
                )

                # 更新记录状态
                self.db_service.update_record_status(record_id, "completed")

                # 清除等待状态
                self.state_manager.clear_waiting_state(openid)

                return self.create_text_msg(openid, to_user, "图片保存成功！")

            except Exception as e:
                return self.create_text_msg(openid, to_user, f"图片处理失败：{str(e)}")
        finally:
            session.close()

    def handle_event_msg(self, msg):
        """
        处理事件消息（如关注、取消关注等）

        Args:
            msg: 解析后的消息字典

        Returns:
            str: 回复的XML消息或success字符串
        """
        event = msg.get("Event", "")

        if event == "subscribe":
            from_user = msg.get("FromUserName", "")
            to_user = msg.get("ToUserName", "")
            welcome_msg = "欢迎！请发送日期+类型（如：20240120收据）来记录信息"
            return self.create_text_msg(from_user, to_user, welcome_msg)

        return "success"

    def handle_msg(self, msg):
        """
        处理所有类型的消息

        Args:
            msg: 解析后的消息字典

        Returns:
            str: 回复的XML消息或success字符串
        """
        msg_type = msg.get("MsgType", "")

        if msg_type == "text":
            return self.handle_text_msg(msg)
        elif msg_type == "image":
            return self.handle_image_msg(msg)
        elif msg_type == "event":
            return self.handle_event_msg(msg)
        else:
            return "success"
