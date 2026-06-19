# 优化功能快速参考指南

快速上手使用已完成的三阶段优化功能。

---

## 1. 后端性能优化

### 启用 Redis 缓存

```bash
# 在 .env 中配置
REDIS_URL=redis://localhost:6379

# 或使用 Docker
docker run -d -p 6379:6379 redis:7-alpine
```

### 查看性能统计

```bash
# 获取查询性能统计
curl -H "Authorization: Bearer {token}" \
  http://localhost:8000/api/performance/query-stats

# 获取缓存统计
curl -H "Authorization: Bearer {token}" \
  http://localhost:8000/api/performance/cache-stats

# 系统健康检查
curl http://localhost:8000/api/performance/health-check

# 清空缓存
curl -X POST -H "Authorization: Bearer {token}" \
  http://localhost:8000/api/performance/cache-clear
```

---

## 2. 前端 UI 增强

### 使用增强仪表板

在 `frontend/app/dashboard/page.tsx` 中：

```typescript
'use client'

import EnhancedDashboard from './enhanced'

export default function DashboardPage() {
  return <EnhancedDashboard />
}
```

### 导入组件

```typescript
import { 
  OrderTrendChart,
  StatusDistributionChart,
  ProcessingTimeChart,
  HourlyActivityChart 
} from '@/components/Charts'

import {
  StatCard,
  QuickActionCard,
  AlertCard,
  MetricItem
} from '@/components/DashboardCards'
```

### 组件使用示例

```typescript
// 统计卡片
<StatCard
  title="总订单数"
  value={1234}
  icon={<PackageIcon />}
  color="blue"
  trend={12}
/>

// 快速操作卡片
<QuickActionCard
  title="查看订单"
  description="浏览所有订单"
  icon="📋"
  onClick={handleClick}
/>

// 告警卡片
<AlertCard
  type="warning"
  title="订单积压"
  description="当前有 100 个订单待处理"
/>
```

---

## 3. 功能增强

### 3.1 WebSocket 实时推送

**后端 - 发送事件**

```python
from app.websocket_manager import publish_order_event, EventType

# 订单创建事件
await publish_order_event(
    event_type=EventType.ORDER_CREATED,
    order_id="ORD001",
    status="pending"
)

# 系统通知
from app.websocket_manager import publish_system_notification

await publish_system_notification(
    title="新订单",
    message="您有一条新订单",
    severity="info"
)
```

**前端 - 接收事件**

```typescript
import { WebSocketClient } from '@/lib/websocket'

const wsClient = new WebSocketClient('client_' + Math.random())

useEffect(() => {
  wsClient.connect().catch(console.error)
  return () => wsClient.disconnect()
}, [])
```

### 3.2 高级搜索

**搜索订单**

```bash
# 多条件搜索
curl "http://localhost:8000/api/orders/search?keyword=订单&status=已完成&page=1&page_size=50" \
  -H "Authorization: Bearer {token}"

# 获取搜索建议
curl "http://localhost:8000/api/orders/search/suggestions?keyword=订&limit=5" \
  -H "Authorization: Bearer {token}"
```

**前端搜索**

```typescript
async function searchOrders(keyword: string, status?: string) {
  const params = new URLSearchParams()
  params.append('keyword', keyword)
  if (status) params.append('status', status)
  
  const response = await fetch(`/api/orders/search?${params}`)
  return response.json()
}
```

### 3.3 数据导出

**导出数据**

```bash
# CSV 导出
curl "http://localhost:8000/api/orders/export?format=csv" \
  -H "Authorization: Bearer {token}" \
  -o orders.csv

# Excel 导出
curl "http://localhost:8000/api/orders/export?format=xlsx" \
  -H "Authorization: Bearer {token}" \
  -o orders.xlsx

# PDF 导出
curl "http://localhost:8000/api/orders/export?format=pdf" \
  -H "Authorization: Bearer {token}" \
  -o orders.pdf
```

**前端导出**

```typescript
async function exportOrders(format: 'csv' | 'xlsx' | 'pdf') {
  const response = await fetch(`/api/orders/export?format=${format}`)
  const blob = await response.blob()
  
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `orders.${format}`
  a.click()
}
```

---

## 4. 配置参考

### 后端配置

```env
# 数据库
DATABASE_URL=postgresql://user:password@localhost/order_bot
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40

# 缓存
REDIS_URL=redis://localhost:6379

# 服务
HOST=0.0.0.0
PORT=8000
WORKERS=4
ENV=production
LOG_LEVEL=INFO

# 安全
SECRET_KEY=your-secret-key-here
```

### 前端配置

```env
# API 基础 URL
NEXT_PUBLIC_API_URL=http://localhost:8000

# WebSocket URL
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

---

## 5. 常用命令

### 后端开发

```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
uvicorn app.main:app --reload

# 生产部署
uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000

# 类型检查
mypy app/

# 代码格式化
black app/
```

### 前端开发

```bash
# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产包
npm run build

# 启动生产服务器
npm start

# 类型检查
npm run type-check

# 代码格式化
npm run lint
```

### Docker 部署

```bash
# 启动所有服务
docker-compose up -d

# 生产部署
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# 查看日志
docker-compose logs -f backend
docker-compose logs -f frontend

# 停止服务
docker-compose down
```

---

## 6. API 文档

### 性能监控

```
GET /api/performance/query-stats
GET /api/performance/cache-stats
GET /api/performance/health-check
POST /api/performance/cache-clear
```

### 搜索

```
GET /api/orders/search
GET /api/orders/search/suggestions
```

### 导出

```
GET /api/orders/export?format=csv|xlsx|pdf
```

### WebSocket

```
ws://localhost:8000/ws/{connection_id}
```

---

## 7. 故障排查

### 缓存不工作？

```bash
# 检查 Redis 连接
redis-cli ping

# 检查环境变量
echo $REDIS_URL

# 查看缓存统计
curl http://localhost:8000/api/performance/cache-stats
```

### 前端图表不显示？

```bash
# 检查 recharts 是否安装
npm ls recharts

# 清空缓存重新构建
rm -rf .next
npm run build

# 启动开发服务器
npm run dev
```

### 搜索结果为空？

```bash
# 检查数据库连接
SELECT COUNT(*) FROM orders;

# 检查索引
SELECT * FROM pg_indexes WHERE tablename = 'orders';

# 重建索引
REINDEX INDEX idx_orders_order_id;
```

### 导出失败？

```bash
# 检查依赖
pip list | grep openpyxl
pip list | grep reportlab

# 安装缺失依赖
pip install openpyxl reportlab
```

---

## 8. 性能优化建议

### 快速提升

1. **启用 Redis**
   - 修改 `.env` 添加 `REDIS_URL`
   - 缓存命中率可达 80%+

2. **调整连接池**
   - 生产环境: `DB_POOL_SIZE=20, DB_MAX_OVERFLOW=40`
   - 支持更多并发

3. **增加 Worker 进程**
   - CPU 核心数 + 1 个 Worker
   - 4 核 CPU → 5 workers

4. **启用深色模式**
   - 减少眼睛疲劳
   - 提升用户体验

### 持续优化

- 定期查看 `/api/performance/query-stats`
- 跟踪慢查询并优化
- 监控缓存命中率
- 进行压力测试

---

## 9. 文档链接

- 📖 [性能优化指南](./PERFORMANCE_TUNING.md)
- 🎨 [前端增强指南](./FRONTEND_ENHANCEMENT.md)
- ⚡ [功能增强指南](./FEATURES_ENHANCEMENT.md)
- 📊 [完整优化报告](./OPTIMIZATION_COMPLETE_REPORT.md)
- 📝 [优化总结](./ENHANCEMENT_SUMMARY.md)

---

## 10. 技术支持

### 获取帮助

1. 查看相应的详细指南文档
2. 检查 API 文档和示例
3. 查看日志和错误信息
4. 参考故障排查章节

### 反馈和改进

- 报告问题
- 提交改进建议
- 分享使用经验

---

**快速参考指南** - 2024 年  
**最后更新**: 2024 年

