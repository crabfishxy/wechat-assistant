# -*- coding: utf-8 -*-
"""
微信公众号服务器主程序
支持消息接收和被动回复
"""

import hashlib
import time
import xml.etree.ElementTree as ET
from flask import Flask, request, render_template_string

import config

app = Flask(__name__)


class WeChatMessageHandler:
    """微信消息处理器"""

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
        # 将token、timestamp、nonce三个参数进行字典序排序
        params = sorted([token, timestamp, nonce])
        # 将三个参数字符串拼接成一个字符串进行sha1加密
        sha1 = hashlib.sha1()
        sha1.update("".join(params).encode("utf-8"))
        hashcode = sha1.hexdigest()
        # 开发者获得加密后的字符串可与signature对比，标识该请求来源于微信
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

        Args:
            msg: 解析后的消息字典

        Returns:
            str: 回复的XML消息或success字符串
        """
        # 获取消息内容
        content = msg.get("Content", "")
        # 获取发送者和接收者
        from_user = msg.get("FromUserName", "")
        to_user = msg.get("ToUserName", "")

        # 这里可以根据不同的消息内容回复不同的内容
        # 当前需求：统一回复"test"
        reply_content = "test"

        return self.create_text_msg(from_user, to_user, reply_content)

    def handle_event_msg(self, msg):
        """
        处理事件消息（如关注、取消关注等）

        Args:
            msg: 解析后的消息字典

        Returns:
            str: 回复的XML消息或success字符串
        """
        event = msg.get("Event", "")

        # 处理关注事件
        if event == "subscribe":
            from_user = msg.get("FromUserName", "")
            to_user = msg.get("ToUserName", "")
            welcome_msg = "test"
            return self.create_text_msg(from_user, to_user, welcome_msg)

        # 其他事件直接返回success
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
        elif msg_type == "event":
            return self.handle_event_msg(msg)
        else:
            # 其他类型消息直接返回success
            return "success"


# 创建消息处理器实例
handler = WeChatMessageHandler()


@app.route("/wx", methods=["GET", "POST"])
def wechat():
    """微信服务器接口"""
    # 签名验证
    signature = request.args.get("signature", "")
    timestamp = request.args.get("timestamp", "")
    nonce = request.args.get("nonce", "")
    echostr = request.args.get("echostr", "")

    # 验证签名
    if not handler.verify(signature, timestamp, nonce, config.WECHAT_TOKEN):
        return "Invalid signature", 403

    # GET请求：微信服务器验证
    if request.method == "GET":
        app.logger.info("Server verified successfully")
        return echostr

    # POST请求：处理微信消息
    if request.method == "POST":
        try:
            # 获取XML数据
            xml_data = request.data
            app.logger.info(f"Received message: {xml_data}")

            # 解析XML
            msg = handler.parse_xml(xml_data)
            app.logger.info(f"Parsed message: {msg}")

            # 处理消息并回复
            reply = handler.handle_msg(msg)
            app.logger.info(f"Reply: {reply}")

            return reply

        except Exception as e:
            app.logger.error(f"Error handling message: {e}")
            # 出错时也返回success，避免微信重复推送
            return "success"


@app.route("/", methods=["GET"])
def index():
    """首页，用于检查服务是否运行"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>微信公众号服务</title>
    </head>
    <body>
        <h1>微信公众号服务正在运行</h1>
        <p>服务器验证接口: <code>/wx</code></p>
        <p>状态: <strong style="color: green;">运行中</strong></p>
    </body>
    </html>
    """
    return html


@app.route("/health", methods=["GET"])
def health():
    """健康检查接口"""
    return {"status": "ok", "service": "wechat-mp"}


if __name__ == "__main__":
    print("=" * 50)
    print("微信公众号服务启动中...")
    print(f"Token: {config.WECHAT_TOKEN}")
    print(f"监听地址: {config.SERVER_HOST}:{config.SERVER_PORT}")
    print(f"服务器URL: http://外网IP/wx")
    print("=" * 50)
    app.run(
        host=config.SERVER_HOST,
        port=config.SERVER_PORT,
        debug=True
    )
