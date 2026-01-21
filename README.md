# 微信公众号助手

基于微信订阅号开发文档实现的智能助手服务，支持用户通过公众号提交带图片的记录（如收据、发票等），使用 PostgreSQL、Redis 和 MinIO 进行数据存储和状态管理。

## 功能特性

- 微信服务器签名验证
- 文本消息格式验证（YYYYMMDD+类型，如：20240120收据）
- 图片消息接收与存储（下载微信图片并上传到 MinIO）
- 用户管理与记录追踪
- Redis 状态管理（等待图片上传状态）
- 数据库持久化存储

## 系统架构

```
微信公众号 -> Flask App -> PostgreSQL (用户/记录数据)
                       -> Redis (状态管理)
                       -> MinIO (图片存储)
```

## 目录结构

```
crabfish-wechat-assistant/
├── app/
│   ├── handlers/
│   │   └── message_handler.py    # 微信消息处理器
│   ├── services/
│   │   ├── database_service.py   # 数据库服务
│   │   ├── state_manager.py      # Redis 状态管理
│   │   └── minio_service.py      # MinIO 对象存储服务
│   └── models.py                 # SQLAlchemy 数据模型
├── main.py                       # Flask 主程序
├── config.py                     # 配置文件
├── init_db.py                    # 数据库初始化脚本
├── Dockerfile                    # Docker 镜像构建
├── docker-compose.yml            # Docker Compose 编排
├── requirements.txt              # Python 依赖
├── .env.example                  # 环境变量示例
└── README.md                     # 说明文档
```

## 快速开始

### 方式一：Docker Compose（推荐）

```bash
# 1. 复制环境变量文件并修改配置
cp .env.example .env
# 编辑 .env 文件，填写微信配置

# 2. 启动所有服务
docker-compose up -d

# 3. 初始化数据库
docker-compose exec app python init_db.py
```

服务将启动在 `http://localhost:8080`

### 方式二：本地开发

#### 前置条件

- Python 3.11+
- PostgreSQL 15
- Redis 7
- MinIO（可选）

#### 安装步骤

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置数据库、Redis、MinIO 和微信信息

# 3. 初始化数据库
python init_db.py

# 4. 启动服务
python main.py
```

## 配置说明

### 环境变量 (.env)

```bash
# PostgreSQL
POSTGRES_PASSWORD=wechat123

# MinIO
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin123

# 微信公众号
WECHAT_TOKEN=your_token_here          # 自定义 Token
WECHAT_APPID=your_appid_here          # 公众号 AppID
WECHAT_SECRET=your_secret_here        # 公众号 AppSecret
```

### 数据持久化

数据通过 bind mounts 存储在本地目录：

- `./data/postgres` - PostgreSQL 数据
- `./data/minio` - MinIO 对象存储

## 使用流程

### 用户操作流程

1. **关注公众号** - 收到欢迎消息
2. **发送日期+类型** - 格式：`YYYYMMDD收据`（如：`20240120收据`）
3. **收到确认** - 系统回复："已记录：20240120 收据，请在1分钟内发送图片"
4. **上传图片** - 在1分钟内发送图片
5. **保存成功** - 系统回复："图片保存成功！"

### 微信公众号后台配置

1. 登录 [微信公众平台](https://mp.weixin.qq.com/)
2. 进入「开发 - 基本配置」
3. 点击「修改配置」：
   - URL: `http://你的服务器IP:8080/wx` 或使用域名
   - Token: 与 `.env` 中设置的 `WECHAT_TOKEN` 一致
   - 消息加密方式: **明文模式**
4. 点击「提交」，验证成功后点击「启用」

## API 接口

| 路由 | 方法 | 说明 |
|------|------|------|
| `/wx` | GET | 微信服务器签名验证 |
| `/wx` | POST | 接收和处理微信消息 |
| `/` | GET | 服务状态首页 |
| `/health` | GET | 健康检查接口 |

## 数据模型

### User（用户）
- `id` - 主键
- `openid` - 微信 OpenID
- `nickname` - 昵称
- `created_at` - 创建时间

### Record（记录）
- `id` - 主键
- `user_id` - 用户 ID
- `record_date` - 记录日期
- `record_type` - 记录类型（收据、发票等）
- `status` - 状态（pending/completed）
- `created_at` - 创建时间

### Image（图片）
- `id` - 主键
- `record_id` - 记录 ID
- `user_id` - 用户 ID
- `minio_bucket` - MinIO 存储桶
- `minio_object_name` - 对象名称
- `file_size` - 文件大小
- `wechat_media_id` - 微信媒体 ID
- `created_at` - 创建时间

## 生产环境部署

### 使用 Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8080 main:app
```

### 使用 systemd 守护进程

```ini
[Unit]
Description=WeChat Assistant Service
After=network.target docker.service postgresql.service redis.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/crabfish-wechat-assistant
ExecStart=/usr/local/bin/gunicorn -w 4 -b 0.0.0.0:8080 main:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 使用 Nginx 反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /wx {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

## 常见问题

### 1. 签名验证失败
- 检查 `.env` 中的 `WECHAT_TOKEN` 是否与微信公众平台配置一致
- 确认服务器时间是否正确

### 2. 消息处理超时
- 微信要求 5 秒内返回响应
- 确保数据库、Redis、MinIO 连接正常

### 3. 图片上传失败
- 检查 MinIO 服务是否正常运行
- 确认 `MINIO_ENDPOINT` 配置正确（容器内使用服务名 `minio:9000`）

## 注意事项

1. 服务器需要公网 IP 或使用内网穿透
2. 微信仅支持 80 端口（需使用反向代理）
3. Token 验证必须在启用消息接收前完成
4. 图片等待状态有效期为 1 分钟
5. 建议使用 HTTPS 保证通信安全

## 参考文档

- [微信公众平台开发文档](https://developers.weixin.qq.com/doc/subscription/guide/dev/start.html)
- [Flask 官方文档](https://flask.palletsprojects.com/)
- [SQLAlchemy 文档](https://docs.sqlalchemy.org/)
- [MinIO 文档](https://min.io/docs/minio/linux/index.html)
