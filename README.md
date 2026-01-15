# 微信公众号服务

基于微信订阅号开发文档实现的微信公众号服务，支持接收消息并自动回复"test"。

## 功能特性

- 微信服务器签名验证
- 接收文本消息并自动回复
- 接收事件消息（如关注事件）
- 支持用户发送任何消息都回复"test"

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置公众号信息

编辑 `config.py` 文件，填写你的公众号配置：

```python
# 修改以下配置
WECHAT_TOKEN = "your_token_here"  # 自定义的Token
WECHAT_APPID = "your_appid_here"  # 公众号AppID
WECHAT_SECRET = "your_secret_here"  # 公众号AppSecret
```

### 3. 启动服务

```bash
python main.py
```

服务将在 `0.0.0.0:8080` 上启动。

### 4. 配置微信公众号后台

1. 登录微信公众平台
2. 进入「开发 - 基本配置」
3. 点击「修改配置」：
   - URL: `http://你的服务器IP/wx`
   - Token: 与 `config.py` 中设置的 `WECHAT_TOKEN` 一致
   - 消息加密方式: 明文模式
4. 点击「提交」，验证成功后点击「启用」

## 目录结构

```
crabfish-wechat-assistant/
├── main.py           # 主程序
├── config.py         # 配置文件
├── requirements.txt  # 依赖列表
└── README.md         # 说明文档
```

## API 接口

### GET /wx
微信服务器验证接口

### POST /wx
接收和处理微信消息

### GET /
首页，检查服务状态

### GET /health
健康检查接口

## 消息处理逻辑

| 消息类型 | 处理方式 |
|---------|---------|
| 文本消息 | 回复"test" |
| 关注事件 | 回复"test" |
| 其他消息 | 返回"success" |

## 生产环境部署

使用 Gunicorn 部署：

```bash
gunicorn -w 4 -b 0.0.0.0:8080 main:app
```

使用 systemd 守护进程：

```ini
[Unit]
Description=WeChat MP Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/crabfish-wechat-assistant
ExecStart=/usr/local/bin/gunicorn -w 4 -b 0.0.0.0:8080 main:app
Restart=always

[Install]
WantedBy=multi-user.target
```

## 注意事项

1. 服务器需要有公网IP
2. 80端口需要被微信服务器访问，如果被占用可使用反向代理
3. Token 验证失败请检查配置和服务器时间
4. 消息处理超过5秒必须返回"success"，否则会重试

## 参考文档

- [微信公众平台开发文档](https://developers.weixin.qq.com/doc/subscription/guide/dev/start.html)
