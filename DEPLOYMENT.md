# 部署指南

完整的系统部署指南，包括开发、测试和生产环境。

## 目录

1. [本地开发部署](#本地开发部署)
2. [Docker 部署](#docker-部署)
3. [生产环境部署](#生产环境部署)
4. [监控和维护](#监控和维护)

## 本地开发部署

### 后端开发设置

1. **创建虚拟环境**

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

2. **安装依赖**

```bash
pip install -r requirements.txt
```

3. **配置环境变量**

```bash
cp .env.example .env
# 编辑 .env 填入必要信息
```

4. **初始化数据库**

```bash
python init_db.py
```

5. **启动开发服务器**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端开发设置

1. **安装依赖**

```bash
cd frontend
npm install
```

2. **配置环境**

```bash
cp .env.example .env.local
# 编辑 .env.local 配置 API_URL
```

3. **启动开发服务器**

```bash
npm run dev
```

访问 http://localhost:3000

## Docker 部署

### 单命令启动

```bash
# 复制环境配置
cp .env.example .env

# 编辑 .env 填入实际信息
vim .env

# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 初始化数据库
docker-compose exec backend python init_db.py
```

### 常用命令

```bash
# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs backend
docker-compose logs frontend
docker-compose logs postgres

# 进入容器
docker-compose exec backend bash
docker-compose exec frontend bash

# 停止服务
docker-compose down

# 重启服务
docker-compose restart backend

# 删除所有数据
docker-compose down -v
```

## 生产环境部署

### 1. 服务器准备

#### 系统要求

- Ubuntu 20.04 LTS 或更新
- 最少 2GB RAM，4GB 推荐
- 至少 20GB 存储空间
- 公网 IP 地址

#### 安装依赖

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装 Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 验证安装
docker --version
docker-compose --version
```

### 2. 应用部署

```bash
# 克隆仓库
git clone https://github.com/yourusername/order-bot-system.git
cd order-bot-system

# 复制并配置环境变量
cp .env.example .env
nano .env  # 编辑填入生产配置
```

### 3. 生产环境配置

```env
# 数据库
DATABASE_URL=postgresql://order_bot:STRONG_PASSWORD@postgres:5432/order_bot
DB_PASSWORD=STRONG_PASSWORD

# Telegram
API_ID=your_api_id
API_HASH=your_api_hash
SENDER_BOT_TOKEN=your_token_here
CHECKER_BOT_TOKEN=your_token_here

# 安全
SECRET_KEY=generate_with_openssl_rand_-base64_32
ALGORITHM=HS256

# 日志
LOG_LEVEL=WARNING  # 生产环境使用 WARNING

# API
CORS_ORIGINS=https://yourdomain.com

# 其他
WORKERS=8
```

### 4. Nginx 反向代理配置

创建 `/etc/nginx/sites-available/order-bot`:

```nginx
upstream backend {
    server backend:8000;
}

upstream frontend {
    server frontend:3000;
}

server {
    listen 80;
    server_name yourdomain.com;
    
    # 重定向到 HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    # SSL 证书配置（使用 Let's Encrypt）
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # SSL 安全设置
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # 前端
    location / {
        proxy_pass http://frontend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_redirect off;
    }

    # API
    location /api/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # 健康检查
    location /health {
        proxy_pass http://backend;
        access_log off;
    }

    # 安全头
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
}
```

启用配置：

```bash
sudo ln -s /etc/nginx/sites-available/order-bot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 5. SSL 证书配置

使用 Let's Encrypt:

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot certonly --standalone -d yourdomain.com
```

### 6. 启动生产服务

```bash
# 使用生产 compose 文件
docker-compose -f docker-compose.yml up -d

# 初始化数据库
docker-compose exec backend python init_db.py

# 查看状态
docker-compose ps
```

### 7. 自动备份设置

创建备份脚本 `backup.sh`:

```bash
#!/bin/bash

BACKUP_DIR="/backups/order-bot"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
DB_BACKUP="$BACKUP_DIR/db_$TIMESTAMP.sql"

mkdir -p $BACKUP_DIR

# 备份数据库
docker-compose exec -T postgres pg_dump -U order_bot order_bot > $DB_BACKUP

# 压缩
gzip $DB_BACKUP

# 删除 7 天前的备份
find $BACKUP_DIR -name "*.sql.gz" -mtime +7 -delete

echo "备份完成: $DB_BACKUP.gz"
```

设置定时任务：

```bash
crontab -e
# 每天 02:00 执行备份
0 2 * * * /path/to/backup.sh
```

## 监控和维护

### 日志检查

```bash
# 查看实时日志
docker-compose logs -f backend

# 查看特定日期的日志
docker-compose logs --since 2024-01-01 backend

# 导出日志文件
docker-compose logs backend > backend.log
```

### 性能监控

```bash
# 查看容器资源使用
docker stats

# 数据库连接数
docker-compose exec postgres psql -U order_bot -c "SELECT count(*) FROM pg_stat_activity;"
```

### 定期维护任务

```bash
# 清理 Docker 未使用的资源
docker system prune -a

# 更新依赖
docker-compose pull
docker-compose up -d

# 检查磁盘空间
df -h

# 数据库优化
docker-compose exec postgres psql -U order_bot -c "VACUUM ANALYZE;"
```

### 告警监控

推荐使用以下工具：

- **Prometheus** - 指标收集
- **Grafana** - 仪表板展示
- **Alertmanager** - 告警管理

## 故障恢复

### 数据库故障恢复

```bash
# 1. 检查数据库状态
docker-compose exec postgres pg_isready

# 2. 重启数据库
docker-compose restart postgres

# 3. 从备份恢复
docker-compose exec -T postgres psql -U order_bot order_bot < backup.sql

# 4. 验证数据
docker-compose exec postgres psql -U order_bot -c "SELECT COUNT(*) FROM orders;"
```

### 应用故障恢复

```bash
# 1. 查看错误日志
docker-compose logs backend

# 2. 重启服务
docker-compose restart backend

# 3. 查看状态
docker-compose ps

# 4. 检查 API
curl http://localhost:8000/health
```

### 网络连接问题

```bash
# 1. 验证容器网络
docker network ls

# 2. 检查容器连接
docker-compose exec backend ping postgres

# 3. 测试 DNS 解析
docker-compose exec backend nslookup postgres
```

## 性能调优

### 数据库优化

```sql
-- 分析查询性能
EXPLAIN ANALYZE SELECT * FROM orders WHERE created_at > NOW() - INTERVAL '1 day';

-- 创建缺失的索引
CREATE INDEX idx_orders_created_at ON orders(created_at);

-- 收集统计信息
ANALYZE orders;
```

### 应用优化

```env
# 增加 worker 进程
WORKERS=8

# 连接池优化
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40

# 缓存配置
CACHE_TTL=3600
```

## 更新和升级

```bash
# 1. 拉取最新代码
git pull origin main

# 2. 构建新镜像
docker-compose build

# 3. 停止现有服务
docker-compose down

# 4. 启动新版本
docker-compose up -d

# 5. 迁移数据库（如需要）
docker-compose exec backend alembic upgrade head

# 6. 验证
docker-compose ps
curl http://localhost:8000/health
```

---

**有问题？** 查看 [README.md](README.md) 或提交 Issue。
