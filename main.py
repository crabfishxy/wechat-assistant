# -*- coding: utf-8 -*-
"""
微信公众号服务器主程序
支持消息接收和被动回复
"""
from flask import Flask, request

import config
from app.handlers.message_handler import WeChatMessageHandler
from app.services.database_service import DatabaseService

app = Flask(__name__)

# 初始化数据库服务
db_service = DatabaseService()
db_service.create_tables()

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
