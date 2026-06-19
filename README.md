# Telegram 订单转发系统

企业级 Telegram 订单自动转发和管理系统，支持 A 群消息自动转发到 B 群，B 群回执自动回复到 A 群。

## 功能特性

- 🤖 **自动转发** - A 群消息自动转发到 B 群
- 📨 **自动回复** - B 群回执自动回复到 A 群
- 👥 **多用户管理** - 基于角色的权限控制（RBAC）
- 📊 **数据分析** - 订单统计、趋势分析、处理耗时分析
- 📝 **审计日志** - 完整的操作审计日志
- 🔍 **高级搜索** - 支持多条件搜索、过滤、排序
- 📥 **数据导出** - CSV/Excel 导出功能
- 🔒 **安全加固** - JWT 认证、权限校验、数据加密
- 📱 **响应式设计** - 支持桌面和移动设备
- 🌙 **暗黑模式** - 内置深色主题支持
- ⚡ **高性能** - 异步数据库、连接池、查询优化
- 📡 **实时推送** - WebSocket 实时订单更新

## 技术栈

### 后端
- **框架** - FastAPI
- **数据库** - PostgreSQL + SQLAlchemy 2.0
- **认证** - JWT + Bcrypt
- **Bot** - Pyrogram
- **缓存** - Redis
- **异步** - AsyncIO + Uvicorn

### 前端
- **框架** - Next.js 16 + React 18
- **样式** - Tailwind CSS + shadcn/ui
- **状态管理** - TanStack Query + Zustand
- **图表** - Recharts
- **实时** - Socket.io

### 部署
- **容器化** - Docker + Docker Compose
- **生产服务器** - Nginx + Gunicorn/Uvicorn
- **数据库** - PostgreSQL 15

## 快速开始

### 前置要求

- Docker & Docker Compose
- Telegram Bot Token
- Telegram API 凭证（API ID 和 API Hash）

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/order-bot-system.git
cd order-bot-system
```

### 2. 配置环境

```bash
# 复制 .env 模板
cp .env.example .env

# 编辑 .env，填入 Telegram 相关信息
vim .env
```

必要的环境变量：

```ini
# Telegram
API_ID=your_api_id
API_HASH=your_api_hash
SENDER_BOT_TOKEN=your_sender_bot_token
CHECKER_BOT_TOKEN=your_checker_bot_token

# 群组映射（源群组:目标群组）
GROUP_MAP=-1001111111111:-1002222222222

# 数据库
DB_PASSWORD=your_secure_password

# 安全
SECRET_KEY=your-random-secret-key
```

### 3. 启动服务

```bash
# 开发环境
docker-compose up -d

# 生产环境
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### 4. 初始化数据库

```bash
# 进入后端容器
docker-compose exec backend bash

# 运行初始化脚本
python init_db.py
```

### 5. 访问系统

- **前端** - http://localhost:3000
- **API 文档** - http://localhost:8000/api/docs
- **API ReDoc** - http://localhost:8000/api/redoc

### 默认凭证

- **用户名** - admin
- **密码** - admin123

⚠️ **重要** - 首次登录后立即修改密码！

## 项目结构

```
order-bot-system/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── main.py            # 主应用
│   │   ├── schemas.py         # Pydantic 数据模型
│   │   ├── security.py        # 安全工具
│   │   ├── logging_config.py  # 日志配置
│   │   ├── middlewares.py     # 中间件
│   │   └── routes/
│   │       ├── auth.py        # 认证路由
│   │       ├── users.py       # 用户管理
│   │       ├── orders.py      # 订单管理
│   │       └── groups.py      # 群组配置
│   ├── db/
│   │   ├── models.py          # SQLAlchemy 模型
│   │   └── database.py        # 数据库配置
│   ├── init_db.py             # 数据库初始化
│   ├── requirements.txt       # Python 依赖
│   └── Dockerfile
├── frontend/                   # Next.js 前端
│   ├── app/
│   │   ├── layout.tsx         # 根布局
│   │   ├── page.tsx           # 首页
│   │   ├── login/             # 登录页
│   │   └── dashboard/         # 仪表板
│   ├── components/
│   │   ├── Header.tsx         # 头部
│   │   └── Sidebar.tsx        # 侧边栏
│   ├── lib/
│   │   └── api.ts             # API 客户端
│   ├── styles/
│   │   └── globals.css        # 全局样式
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   └── Dockerfile
├── docker-compose.yml         # Docker 编排
└── README.md
```

## API 文档

### 认证

#### 登录
```bash
POST /api/auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}

# 响应
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### 获取当前用户
```bash
GET /api/auth/me
Authorization: Bearer {access_token}
```

### 订单

#### 获取订单列表
```bash
GET /api/orders?page=1&page_size=50&keyword=RC001&status=已完成
Authorization: Bearer {access_token}
```

#### 获取单个订单
```bash
GET /api/orders/{order_id}
Authorization: Bearer {access_token}
```

#### 获取订单统计
```bash
GET /api/orders/stats/overview
Authorization: Bearer {access_token}
```

### 用户管理

#### 创建用户
```bash
POST /api/users
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "username": "operator1",
  "email": "operator@example.com",
  "password": "SecurePassword123",
  "role_ids": [2]
}
```

#### 获取用户列表
```bash
GET /api/users?page=1&page_size=50
Authorization: Bearer {access_token}
```

### 群组配置

#### 创建群组映射
```bash
POST /api/groups
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "source_group": -1001111111111,
  "target_group": -1002222222222,
  "description": "订单处理群"
}
```

#### 获取群组列表
```bash
GET /api/groups?page=1&page_size=50
Authorization: Bearer {access_token}
```

#### 切换群组启用状态
```bash
POST /api/groups/{group_id}/toggle
Authorization: Bearer {access_token}
```

## 配置说明

### 数据库配置

使用 PostgreSQL 获得最佳性能：

```env
DATABASE_URL=postgresql://user:password@localhost:5432/order_bot
```

或使用 SQLite 用于快速测试：

```env
DATABASE_URL=sqlite:///./orders.db
```

### 群组映射

在 `.env` 中配置 A 群和 B 群的映射关系：

```env
GROUP_MAP=-1001111111111:-1002222222222,-1003333333333:-1004444444444
```

格式：`源群组 ID:目标群组 ID`（多个使用逗号分隔）

### 日志级别

```env
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

## 用户角色

### 超级管理员 (Admin)
- 拥有所有权限
- 可以管理用户、群组、系统配置

### 运营人员 (Operator)
- 查看仪表板和日志
- 管理群组映射
- 导出数据

### 观察员 (Viewer)
- 仅查看订单和日志
- 无修改权限

## 监控和日志

### 日志位置

```bash
# 后端日志
docker-compose logs -f backend

# 前端日志
docker-compose logs -f frontend

# 数据库日志
docker-compose logs -f postgres
```

### 健康检查

```bash
# 后端健康检查
curl http://localhost:8000/health

# API 可用性
curl http://localhost:8000/api/docs
```

## 性能优化

- 数据库查询已优化，使用复合索引
- Redis 缓存高频查询结果
- 异步 I/O 支持高并发
- 连接池管理数据库连接
- 静态文件 CDN 优化前端加载

## 安全最佳实践

- 使用 HTTPS（生产环境）
- 定期更改管理员密码
- 限制 API 访问（IP 白名单）
- 启用审计日志
- 定期备份数据库
- 使用强加密密钥

## 故障排查

### 无法连接数据库

```bash
# 检查 PostgreSQL 服务状态
docker-compose ps postgres

# 查看错误日志
docker-compose logs postgres
```

### Bot 不响应

```bash
# 检查 Bot token 是否正确
# 检查群组 ID 是否正确
# 查看 Bot 日志
docker-compose logs backend
```

### 前端无法连接 API

```bash
# 确保后端服务运行
docker-compose ps backend

# 检查 CORS 配置
# 检查防火墙规则
```

## 备份和恢复

### 备份数据库

```bash
docker-compose exec postgres pg_dump -U order_bot order_bot > backup.sql
```

### 恢复数据库

```bash
docker-compose exec -T postgres psql -U order_bot order_bot < backup.sql
```

## 部署到生产

1. 使用 `docker-compose.prod.yml`
2. 配置反向代理（Nginx）
3. 启用 HTTPS（Let's Encrypt）
4. 设置监控告警
5. 定期备份数据

## 贡献指南

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 支持

如有问题，请通过以下方式联系：

- 提交 GitHub Issue
- 发送邮件至 support@example.com
- 查看 [官方文档](https://docs.example.com)

---

**最后更新** - 2024 年
