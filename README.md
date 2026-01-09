# Email Service - 生产级邮件服务系统

一个功能完整的邮件服务系统，支持事务性邮件和营销邮件的发送、追踪和管理。

## 特性

✅ **多提供商支持**: SMTP 及其他邮件服务提供商，支持失败切换  
✅ **模板系统**: Jinja2 模板引擎，支持变量替换和个性化  
✅ **异步队列**: Celery + Redis 实现高性能异步处理  
✅ **追踪统计**: 打开率、点击率追踪，详细的统计报告  
✅ **订阅管理**: 完整的订阅/退订功能，符合 GDPR 规范  
✅ **自动重试**: 智能失败重试和提供商切换  
✅ **Docker 部署**: 完整的容器化部署方案  

## 技术栈

- **Web 框架**: FastAPI 0.104+
- **任务队列**: Celery 5.3+ + Redis 7+
- **数据库**: PostgreSQL 15+ + SQLAlchemy 2.0
- **邮件发送**: aiosmtplib (异步 SMTP)
- **模板引擎**: Jinja2 3.1+
- **部署**: Docker + Docker Compose

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd python-mastery
```

### 2. 配置环境变量

```bash
cp docker/.env.example docker/.env
# 编辑 docker/.env，配置你的 SMTP 凭据
```

### 3. 使用 Docker Compose 启动

```bash
cd docker
docker-compose up -d
```

服务将在以下端口启动:
- **API**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs
- **Flower (Celery 监控)**: http://localhost:5555
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

### 4. 运行数据库迁移

```bash
# 进入 API 容器
docker-compose exec api bash

# 运行迁移
alembic upgrade head
```

## 本地开发

### 1. 安装依赖

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 2. 配置环境变量

创建 `.env` 文件:

```bash
DATABASE_URL=postgresql://emailuser:emailpass@localhost:5432/emaildb
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
EMAIL_PROVIDERS=[{"name":"smtp","type":"smtp","priority":1,"config":{"host":"smtp.gmail.com","port":587,"username":"your-email","password":"your-password","use_tls":true},"enabled":true}]
```

### 3. 启动服务

```bash
# 启动 FastAPI
python -m email_service.main

# 启动 Celery Worker（新终端）
celery -A email_service.tasks.celery_app worker --loglevel=info

# 启动 Celery Beat（新终端）
celery -A email_service.tasks.celery_app beat --loglevel=info
```

## 项目结构

```
email_service/
├── models/              # 数据库模型
├── schemas/             # Pydantic 验证模式
├── services/            # 业务逻辑层
├── providers/           # 邮件提供商
├── tasks/               # Celery 任务
├── api/v1/              # API 端点
├── utils/               # 工具模块
├── config.py            # 配置管理
├── database.py          # 数据库连接
├── exceptions.py        # 自定义异常
└── main.py              # FastAPI 应用
```

## API 文档

启动服务后访问:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 主要端点

#### 邮件发送
- `POST /api/v1/emails/send` - 发送单封邮件
- `POST /api/v1/emails/send-async` - 异步发送
- `POST /api/v1/emails/send-batch` - 批量发送

#### 模板管理
- `GET /api/v1/templates` - 列出所有模板
- `POST /api/v1/templates` - 创建模板
- `GET /api/v1/templates/{id}` - 获取模板详情
- `PUT /api/v1/templates/{id}` - 更新模板

#### 追踪
- `GET /api/v1/tracking/pixel/{id}.gif` - 打开率追踪
- `GET /api/v1/tracking/click/{code}` - 点击率追踪

#### 订阅管理
- `POST /api/v1/subscriptions/subscribe` - 订阅
- `POST /api/v1/subscriptions/unsubscribe` - 退订

## 数据库迁移

使用 Alembic 管理数据库结构:

```bash
# 创建新迁移
alembic revision --autogenerate -m "描述"

# 应用迁移
alembic upgrade head

# 回滚
alembic downgrade -1

# 查看历史
alembic history
```

## 配置 SMTP 提供商

### Gmail

1. 启用两步验证
2. 生成应用专用密码: https://myaccount.google.com/apppasswords
3. 在 `.env` 中配置:

```bash
EMAIL_PROVIDERS=[{
  "name": "gmail",
  "type": "smtp",
  "priority": 1,
  "config": {
    "host": "smtp.gmail.com",
    "port": 587,
    "username": "your-email@gmail.com",
    "password": "your-app-password",
    "use_tls": true
  },
  "enabled": true
}]
```

### Outlook

```bash
EMAIL_PROVIDERS=[{
  "name": "outlook",
  "type": "smtp",
  "priority": 1,
  "config": {
    "host": "smtp-mail.outlook.com",
    "port": 587,
    "username": "your-email@outlook.com",
    "password": "your-password",
    "use_tls": true
  },
  "enabled": true
}]
```

## 监控

### Celery Flower

访问 http://localhost:5555 查看:
- 任务执行状态
- Worker 监控
- 队列统计
- 任务历史

### 健康检查

```bash
curl http://localhost:8000/health
```

## 测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_providers.py

# 生成覆盖率报告
pytest --cov=email_service --cov-report=html
```

## 生产部署建议

1. **环境变量**: 使用 Kubernetes Secrets 或 AWS Secrets Manager
2. **数据库**: 使用托管 PostgreSQL（AWS RDS, Google Cloud SQL）
3. **Redis**: 使用托管 Redis（AWS ElastiCache, Redis Cloud）
4. **监控**: 集成 Prometheus + Grafana
5. **日志**: 集成 ELK Stack 或 Loki
6. **HTTPS**: 使用 Nginx/Traefik 反向代理 + Let's Encrypt

## 故障排除

### 数据库连接失败

```bash
# 检查 PostgreSQL 是否运行
docker-compose ps postgres

# 查看日志
docker-compose logs postgres
```

### Celery Worker 无法启动

```bash
# 检查 Redis 连接
redis-cli -h localhost ping

# 查看 Worker 日志
docker-compose logs celery_worker
```

### SMTP 认证失败

- 确认 SMTP 凭据正确
- 检查是否启用了两步验证（Gmail）
- 使用应用专用密码而非账户密码

## 许可证

本项目遵循 [MIT License](LICENSE.md)

## 贡献

欢迎提交 Issue 和 Pull Request！

---

🚀 由 [Qoder](https://qoder.com) 生成
