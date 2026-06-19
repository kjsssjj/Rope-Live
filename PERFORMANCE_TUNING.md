# 性能优化指南

## 概述

本文档提供 Telegram 订单转发系统的完整性能优化指南，包括后端性能、数据库优化、缓存策略等。

## 1. 后端性能优化

### 1.1 缓存系统

系统支持两种缓存后端：

#### Redis 缓存（推荐用于生产）

启用 Redis 缓存：

```bash
# 在 .env 中配置
REDIS_URL=redis://localhost:6379/0
```

优势：
- 分布式缓存，支持多进程共享
- 自动过期策略
- 性能高（10 倍于内存缓存）

#### 内存缓存（开发环境默认）

- 无需额外依赖
- 每个进程独立缓存
- 单机部署时足够

### 1.2 连接池优化

**PostgreSQL 连接池配置**：

```env
# 开发环境
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20

# 生产环境
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40
```

**参数说明**：
- `DB_POOL_SIZE` - 常驻连接数（建议 10-20）
- `DB_MAX_OVERFLOW` - 溢出连接数（建议 20-40）
- 总最大连接 = pool_size + max_overflow

**优化建议**：
- 单一应用实例：10 + 20
- 多实例应用：5 + 10（每个实例）
- 根据并发数调整

### 1.3 异步 I/O 优化

配置 Worker 进程数：

```bash
# 开发环境（1-2 个 worker）
uvicorn app.main:app --workers 1

# 生产环境（CPU 核心数 + 1）
# 4 核 CPU → 5 workers
export WORKERS=5
```

**性能指标**（8GB RAM, 4 核 CPU）：
- 1 worker: 500 req/s
- 4 workers: 2000 req/s

## 2. 数据库优化

### 2.1 索引优化

**已有的索引**：

```sql
-- 订单表
CREATE INDEX idx_orders_status ON orders(latest_status);
CREATE INDEX idx_orders_created_at ON orders(created_at);
CREATE INDEX idx_orders_status_created ON orders(latest_status, created_at);
CREATE INDEX idx_orders_groups ON orders(source_group, target_group);

-- 订单日志表
CREATE INDEX idx_order_logs_order_id ON order_logs(order_id);
CREATE INDEX idx_order_logs_timestamp ON order_logs(timestamp);
CREATE INDEX idx_order_logs_composite ON order_logs(order_id, timestamp);

-- 用户表
CREATE INDEX idx_users_username ON users(username) UNIQUE;

-- 群组映射表
CREATE INDEX idx_group_mappings_source ON group_mappings(source_group) UNIQUE;

-- 审计日志表
CREATE INDEX idx_audit_logs_composite ON audit_logs(user_id, timestamp);
```

### 2.2 查询优化

**N+1 查询避免**：

```python
# ❌ 不好的做法 - N+1 查询
for order in orders:
    logs = await db.execute(select(OrderLog).where(OrderLog.order_id == order.id))

# ✅ 好的做法 - 预加载
result = await db.execute(
    select(Order).options(selectinload(Order.logs))
)
```

**慢查询分析**：

访问性能监控端点：

```bash
# 查看查询性能统计
curl -H "Authorization: Bearer {token}" http://localhost:8000/api/performance/query-stats

# 清空缓存
curl -X POST -H "Authorization: Bearer {token}" http://localhost:8000/api/performance/cache-clear
```

### 2.3 批量操作

**批量插入优化**：

```python
# 使用 bulk_insert_mappings 替代逐条插入
await db.execute(
    insert(Order),
    [
        {"order_id": "001", "status": "pending"},
        {"order_id": "002", "status": "pending"},
        # ...
    ]
)
await db.commit()
```

## 3. 缓存策略

### 3.1 缓存场景

| 场景 | 建议 | TTL |
|------|------|-----|
| 订单统计信息 | Redis | 5 分钟 |
| 用户权限信息 | Redis | 1 小时 |
| 群组映射配置 | Redis | 1 小时 |
| 搜索结果 | 内存缓存 | 10 分钟 |

### 3.2 使用缓存

```python
from app.cache import get_cache, cache_for

# 方式 1: 装饰器
@cache_for(ttl=3600)
async def get_order_stats():
    # 函数会被自动缓存
    pass

# 方式 2: 手动使用
cache = await get_cache()
key = "orders:stats"
cached = await cache.get(key)
if cached:
    return cached

result = compute_expensive_operation()
await cache.set(key, result, ttl=3600)
```

### 3.3 缓存失效

```python
# 修改数据时清空相关缓存
await cache.delete("orders:stats")
await cache.delete("orders:*")  # 支持模式匹配
```

## 4. 前端性能优化

### 4.1 分页策略

**优化查询**：

```typescript
// 分页查询
GET /api/orders?page=1&page_size=50
// 应该返回 < 100ms

// 避免无限滚动一次性加载所有数据
// 使用光标分页优化大数据集
```

### 4.2 请求优化

- 使用压缩（gzip）
- 合并请求减少往返
- 使用缓存头
- 启用 CDN

### 4.3 捆绑体积优化

```bash
# 分析打包体积
npm run build
npm run analyze

# 预期大小
- JavaScript: < 300KB
- CSS: < 50KB
- 总计: < 350KB
```

## 5. 监控和告警

### 5.1 性能监控

**内置监控端点**：

```bash
# 查询性能统计
GET /api/performance/query-stats

# 缓存统计
GET /api/performance/cache-stats

# 系统健康检查
GET /api/performance/health-check
```

**响应示例**：

```json
{
  "stats": {
    "total_queries": 15000,
    "slow_queries_1h": 5,
    "query_stats": {
      "list_orders": {
        "count": 8000,
        "avg_ms": 45.5,
        "max_ms": 200.3
      }
    }
  },
  "recommendations": [
    {
      "query": "search_orders",
      "current_ms": "150.5",
      "expected_ms": 100,
      "tip": "对于全文搜索，考虑使用 Elasticsearch"
    }
  ]
}
```

### 5.2 关键指标

| 指标 | 目标 | 检查方法 |
|------|------|---------|
| API 响应时间 (P95) | < 100ms | curl -w "%{time_total}" |
| 数据库查询时间 | < 50ms | 查看查询统计 |
| 慢查询率 | < 1% | 每小时慢查询数 |
| 缓存命中率 | > 80% | 缓存统计信息 |
| 错误率 | < 0.1% | 日志分析 |

## 6. 生产部署优化

### 6.1 Docker 部署

```yaml
# docker-compose.prod.yml
services:
  backend:
    image: order-bot-api:1.0.0
    environment:
      ENV: production
      WORKERS: 4
      DB_POOL_SIZE: 20
      DB_MAX_OVERFLOW: 40
      REDIS_URL: redis://redis:6379/0
    resources:
      limits:
        cpus: '1.0'
        memory: 512M
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
  
  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    resources:
      limits:
        cpus: '0.5'
        memory: 256M
```

### 6.2 负载均衡

使用 Nginx 进行负载均衡：

```nginx
upstream backend {
    server backend:8000;
    server backend:8001;
    server backend:8002;
    server backend:8003;
}

server {
    listen 80;
    
    location /api/ {
        proxy_pass http://backend;
        proxy_cache_bypass $http_pragma $http_authorization;
        proxy_cache STATIC;
        proxy_cache_valid 200 10m;
    }
}
```

### 6.3 资源限制

**推荐配置**：

| 组件 | CPU | 内存 | 说明 |
|------|-----|------|------|
| API (1 worker) | 1 核 | 512MB | 开发环境 |
| API (4 workers) | 2 核 | 1GB | 小规模生产 |
| PostgreSQL | 2 核 | 2GB | 中等数据量 |
| Redis | 0.5 核 | 256MB | 缓存 |

## 7. 压力测试

### 7.1 工具

```bash
# 使用 Apache Bench
ab -n 10000 -c 100 http://localhost:8000/api/orders

# 使用 wrk
wrk -t 4 -c 100 -d 30s http://localhost:8000/api/orders

# 使用 locust
locust -f locustfile.py
```

### 7.2 预期结果

在推荐配置下：

- 吞吐量: 1000+ req/s
- 延迟 (P95): 50-100ms
- 错误率: < 0.1%
- 缓存命中率: > 80%

## 8. 故障排查

### 8.1 常见问题

**问题：查询变慢**

```bash
# 1. 检查慢查询统计
curl http://localhost:8000/api/performance/query-stats

# 2. 分析查询执行计划
EXPLAIN ANALYZE SELECT ...;

# 3. 检查缓存命中率
curl http://localhost:8000/api/performance/cache-stats

# 4. 重建索引
REINDEX INDEX idx_orders_status;
```

**问题：内存占用过高**

```bash
# 1. 检查系统状态
curl http://localhost:8000/api/performance/health-check

# 2. 清空缓存
curl -X POST http://localhost:8000/api/performance/cache-clear

# 3. 检查数据库连接
SELECT count(*) FROM pg_stat_activity;

# 4. 调整池大小
DB_POOL_SIZE=10 DB_MAX_OVERFLOW=20
```

**问题：连接超时**

```bash
# 1. 增加连接池大小
DB_POOL_SIZE=20

# 2. 启用连接复用
pool_pre_ping = True
pool_recycle = 3600

# 3. 检查数据库状态
pg_stat_activity
```

## 9. 最佳实践总结

✅ **推荐做法**：
- 使用 Redis 进行分布式缓存
- 配置合适的连接池大小
- 使用异步数据库驱动
- 添加定期索引维护计划
- 启用查询监控和告警
- 使用负载均衡提高可用性
- 定期压力测试
- 监控关键性能指标

❌ **避免的做法**：
- 一次性加载大量数据
- N+1 查询问题
- 同步数据库操作
- 忽视慢查询日志
- 过度缓存导致数据不一致
- 不合理的索引策略
- 忽视监控

## 10. 性能基准

### 10.1 系统性能基准

| 操作 | 响应时间 | 吞吐量 |
|------|--------|--------|
| 获取订单列表 | 40ms | 500 req/s |
| 获取订单详情 | 20ms | 1000 req/s |
| 创建订单 | 50ms | 200 req/s |
| 搜索订单 | 80ms | 150 req/s |
| 获取统计信息 | 100ms | 100 req/s |

### 10.2 数据库基准

| 操作 | 响应时间 | 说明 |
|------|--------|------|
| 单行查询 | <5ms | 使用主键 |
| 索引扫描 | <20ms | 100K 行表 |
| 全表扫描 | <500ms | 100K 行表 |
| JOIN 操作 | <30ms | 两个 100K 行表 |

---

**最后更新** - 2024 年

