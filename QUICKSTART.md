# 快速开始指南

5 分钟内启动 Telegram 订单转发系统。

## 前置要求

- Docker & Docker Compose
- Telegram Bot Token（从 @BotFather 获取）
- Telegram API 凭证

## Step 1: 获取 Telegram 凭证

### 获取 Telegram API ID 和 Hash

1. 访问 https://my.telegram.org/auth
2. 使用你的 Telegram 账号登录
3. 进入 "API development tools"
4. 填写表单并创建应用
5. 获取 **api_id** 和 **api_hash**

### 获取 Bot Token

1. 在 Telegram 中搜索 @BotFather
2. 发送 `/newbot` 命令
3. 按照提示创建机器人
4. 获取 **bot token**

## Step 2: 配置环境

```bash
# 克隆项目
git clone https://github.com/yourusername/order-bot-system.git
cd order-bot-system

# 复制配置文件
cp .env.example .env
```

## Step 3: 编辑 .env 文件

```bash
vim .env
```

填入以下信息：

```env
# Telegram API
API_ID=你的_api_id
API_HASH=你的_api_hash

# Bot Tokens（需要创建两个 Bot）
SENDER_BOT_TOKEN=第一个_bot_token
CHECKER_BOT_TOKEN=第二个_bot_token

# 群组 ID（从你想要连接的群组中获取）
# 可以先使用 -1001111111111 的格式测试
GROUP_MAP=-1001111111111:-1002222222222

# 安全密钥（自动生成或修改）
SECRET_KEY=你的_随机_密钥

# 数据库密码
DB_PASSWORD=你的_安全_密码
```

## Step 4: 启动系统

```bash
# 启动所有服务
docker-compose up -d

# 等待服务启动（大约 30 秒）
sleep 30

# 初始化数据库
docker-compose exec backend python init_db.py
```

## Step 5: 访问系统

打开浏览器访问：

- **前端仪表板** - http://localhost:3000
- **API 文档** - http://localhost:8000/api/docs

### 默认登录凭证

```
用户名: admin
密码: admin123
```

⚠️ **重要**：首次登录后立即修改密码！

## Step 6: 配置群组（可选）

1. 登录前端系统
2. 进入 "群组配置"
3. 添加源群组和目标群组的映射

## 测试系统

### 1. 获取群组 ID

在 Telegram 群组中发送消息：

```
@raw_data_bot
```

查看返回的信息中的 `chat.id`

### 2. 测试转发

1. 将两个 Bot 添加到相应的群组
2. 在源群组 (A) 中发送包含订单号的消息
3. 检查目标群组 (B) 是否收到转发消息

### 3. 查看日志

```bash
# 查看后端日志
docker-compose logs -f backend

# 查看数据库
docker-compose exec postgres psql -U order_bot -d order_bot -c "SELECT * FROM orders LIMIT 5;"
```

## 常见问题

### Q: Bot 无法接收消息？

A: 检查以下项：
- Bot token 是否正确
- Bot 是否被添加到群组
- 群组 ID 是否正确
- 防火墙是否阻止了连接

### Q: 无法登录前端？

A: 
- 确保后端服务运行正常：`docker-compose ps`
- 检查数据库初始化：`docker-compose logs backend`
- 尝试清除浏览器缓存

### Q: 数据库连接失败？

A:
```bash
# 检查 PostgreSQL 服务
docker-compose ps postgres

# 查看 PostgreSQL 日志
docker-compose logs postgres

# 重启数据库
docker-compose restart postgres
```

### Q: 如何查看和修改群组映射？

A:
1. 登录管理员账号
2. 进入 "群组配置"
3. 添加新映射或编辑现有映射
4. 配置会实时生效

## 生产部署建议

### 基本安全

1. **修改所有密码**
   - 管理员密码
   - 数据库密码
   - Redis 密码（如果启用）

2. **配置 HTTPS**
   ```bash
   # 获取 SSL 证书（使用 Let's Encrypt）
   sudo certbot certonly --standalone -d yourdomain.com
   ```

3. **设置反向代理**
   - 使用 Nginx 或 Traefik
   - 配置 SSL/TLS
   - 启用 CORS 限制

### 性能优化

1. **增加 Worker 进程**
   ```env
   WORKERS=8
   ```

2. **启用 Redis 缓存**
   ```env
   REDIS_URL=redis://redis:6379/0
   ```

3. **定期备份**
   ```bash
   # 创建备份脚本
   crontab -e
   # 0 2 * * * /path/to/backup.sh
   ```

## 下一步

- 查看完整的 [README.md](README.md)
- 了解 [部署指南](DEPLOYMENT.md)
- 查看 [性能优化](OPTIMIZATION.md)

## 获得帮助

- 🐛 提交 [GitHub Issue](https://github.com/yourusername/order-bot-system/issues)
- 📖 查看 [API 文档](http://localhost:8000/api/docs)
- 💬 参考 [FAQ](https://github.com/yourusername/order-bot-system/wiki/FAQ)

---

祝你使用愉快！🎉
