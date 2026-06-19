# 功能增强指南

## 概述

本文档介绍了三项重要的功能增强：WebSocket 实时推送、高级搜索、数据导出。

---

## 1. WebSocket 实时推送

### 1.1 连接管理器 (`backend/app/websocket_manager.py`)

**功能**：
- 管理多个 WebSocket 连接
- 广播消息给所有客户端
- 发送消息给特定用户
- 事件历史记录
- 连接统计

**关键类**：

```python
from app.websocket_manager import connection_manager, EventType

# 连接建立
await connection_manager.connect(connection_id, websocket, user_id)

# 广播消息
await connection_manager.broadcast({
    "type": "order_event",
    "message": "新订单已创建"
})

# 发送给特定用户
await connection_manager.send_to_user(user_id, {
    "type": "notification",
    "message": "您有一条新消息"
})

# 获取统计
stats = connection_manager.get_connection_stats()
```

### 1.2 事件类型

```python
class EventType(str, Enum):
    ORDER_CREATED = "order_created"
    ORDER_UPDATED = "order_updated"
    ORDER_COMPLETED = "order_completed"
    STATUS_CHANGED = "status_changed"
    SYSTEM_NOTIFICATION = "system_notification"
    PERFORMANCE_ALERT = "performance_alert"
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
```

### 1.3 API 端点集成

**WebSocket 端点**：

```
ws://localhost:8000/ws/{connection_id}
```

**示例实现**：

```python
from fastapi import WebSocket, WebSocketDisconnect
from app.websocket_manager import connection_manager

@app.websocket("/ws/{connection_id}")
async def websocket_endpoint(websocket: WebSocket, connection_id: str):
    await websocket.accept()
    await connection_manager.connect(connection_id, websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            # 处理接收到的消息
            await connection_manager.broadcast({"message": data})
    except WebSocketDisconnect:
        await connection_manager.disconnect(connection_id, websocket)
```

### 1.4 发布事件

```python
from app.websocket_manager import publish_order_event, EventType

# 订单创建事件
await publish_order_event(
    event_type=EventType.ORDER_CREATED,
    order_id="ORD001",
    status="pending",
    user_id="user1"
)

# 系统通知
from app.websocket_manager import publish_system_notification

await publish_system_notification(
    title="系统维护",
    message="系统将在 23:00 进行维护",
    severity="warning"
)

# 性能告警
from app.websocket_manager import publish_performance_alert

await publish_performance_alert(
    metric_name="cpu_usage",
    current_value=85.5,
    threshold=80.0,
    severity="warning"
)
```

### 1.5 前端 WebSocket 客户端

```typescript
// lib/websocket.ts
export class WebSocketClient {
  private socket: WebSocket | null = null
  private connectionId: string
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 3000

  constructor(connectionId: string) {
    this.connectionId = connectionId
  }

  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
        const url = `${protocol}//${window.location.host}/ws/${this.connectionId}`
        
        this.socket = new WebSocket(url)
        
        this.socket.onopen = () => {
          console.log('WebSocket 已连接')
          this.reconnectAttempts = 0
          resolve()
        }
        
        this.socket.onmessage = (event) => {
          this.handleMessage(JSON.parse(event.data))
        }
        
        this.socket.onclose = () => {
          console.log('WebSocket 已断开')
          this.attemptReconnect()
        }
        
        this.socket.onerror = (error) => {
          console.error('WebSocket 错误:', error)
          reject(error)
        }
      } catch (error) {
        reject(error)
      }
    })
  }

  private handleMessage(data: any) {
    switch (data.type) {
      case 'order_event':
        this.onOrderEvent(data)
        break
      case 'notification':
        this.onNotification(data)
        break
      case 'performance_alert':
        this.onPerformanceAlert(data)
        break
      default:
        console.log('未知消息类型:', data.type)
    }
  }

  private onOrderEvent(data: any) {
    // 处理订单事件
    console.log('订单事件:', data)
  }

  private onNotification(data: any) {
    // 处理通知
    console.log('通知:', data)
  }

  private onPerformanceAlert(data: any) {
    // 处理性能告警
    console.log('性能告警:', data)
  }

  private attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      setTimeout(() => {
        this.connect()
      }, this.reconnectDelay)
    }
  }

  disconnect() {
    if (this.socket) {
      this.socket.close()
    }
  }

  send(message: any) {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify(message))
    }
  }
}
```

---

## 2. 高级搜索

### 2.1 搜索引擎 (`backend/app/advanced_search.py`)

**功能**：
- 多条件组合查询
- 关键词模糊搜索
- 日期范围过滤
- 搜索建议
- 搜索缓存

**基本用法**：

```python
from app.advanced_search import AdvancedSearch
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta

# 复杂搜索
results = await AdvancedSearch.search_orders(
    db=db,
    keyword="订单",          # 关键词
    status="已完成",         # 状态
    source_group=123,        # 源群组
    target_group=456,        # 目标群组
    date_from=datetime.now() - timedelta(days=7),  # 起始日期
    date_to=datetime.now(),  # 结束日期
    sort_by="created_at",    # 排序字段
    sort_order="desc",       # 排序方向
    page=1,                  # 页码
    page_size=50             # 每页大小
)

print(results)
# {
#     "items": [...],
#     "total": 100,
#     "page": 1,
#     "page_size": 50,
#     "total_pages": 2
# }
```

### 2.2 搜索建议

```python
# 获取搜索建议
suggestions = await AdvancedSearch.get_search_suggestions(
    db=db,
    keyword="订单",
    limit=5
)
# ['订单001', '订单002', '订单003']

# 获取热搜排行
trending = await AdvancedSearch.get_trending_searches()
# [
#     {"term": "订单号001", "count": 150, "trend": "up"},
#     ...
# ]
```

### 2.3 API 端点

```python
@router.get("/api/orders/search")
async def search_orders(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    source_group: Optional[int] = None,
    target_group: Optional[int] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """高级搜索订单"""
    results = await AdvancedSearch.search_orders(
        db=db,
        keyword=keyword,
        status=status,
        source_group=source_group,
        target_group=target_group,
        date_from=date_from,
        date_to=date_to,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size,
    )
    return results


@router.get("/api/orders/search/suggestions")
async def get_search_suggestions(
    keyword: str = Query(..., min_length=2),
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    """获取搜索建议"""
    suggestions = await AdvancedSearch.get_search_suggestions(
        db=db,
        keyword=keyword,
        limit=limit,
    )
    return {"suggestions": suggestions}
```

### 2.4 前端集成

```typescript
// 搜索函数
async function searchOrders(criteria: SearchCriteria) {
  const params = new URLSearchParams()
  
  if (criteria.keyword) params.append('keyword', criteria.keyword)
  if (criteria.status) params.append('status', criteria.status)
  if (criteria.dateFrom) params.append('date_from', criteria.dateFrom.toISOString())
  if (criteria.dateTo) params.append('date_to', criteria.dateTo.toISOString())
  
  const response = await fetch(`/api/orders/search?${params}`)
  return response.json()
}

// 搜索建议
async function getSearchSuggestions(keyword: string) {
  const response = await fetch(`/api/orders/search/suggestions?keyword=${keyword}`)
  return response.json()
}
```

---

## 3. 数据导出

### 3.1 导出服务 (`backend/app/export_service.py`)

**支持格式**：
- CSV（逗号分隔值）
- XLSX（Excel）
- PDF（便携文档）

**基本用法**：

```python
from app.export_service import OrderExporter, ExportFormat

# CSV 导出
csv_bytes = await OrderExporter.export_to_csv(orders)

# Excel 导出
xlsx_bytes = await OrderExporter.export_to_xlsx(orders)

# PDF 导出
pdf_bytes = await OrderExporter.export_to_pdf(orders, title="订单数据")
```

### 3.2 导出 API 端点

```python
from fastapi import StreamingResponse
from app.export_service import OrderExporter

@router.get("/api/orders/export")
async def export_orders(
    format: str = Query("xlsx", regex="^(csv|xlsx|pdf)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """导出订单数据"""
    # 获取订单列表
    result = await db.execute(select(Order))
    orders = result.scalars().all()
    
    # 根据格式导出
    if format == "csv":
        content = await OrderExporter.export_to_csv(orders)
        media_type = "text/csv"
        filename = f"orders_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    elif format == "xlsx":
        content = await OrderExporter.export_to_xlsx(orders)
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = f"orders_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    else:  # pdf
        content = await OrderExporter.export_to_pdf(orders)
        media_type = "application/pdf"
        filename = f"orders_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    
    return StreamingResponse(
        iter([content]),
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
```

### 3.3 导出任务管理

```python
from app.export_service import get_export_task_manager

# 创建导出任务
task_manager = get_export_task_manager()
task_id = task_manager.create_task("order_export")

# 更新任务状态
task_manager.update_task(task_id, status="processing", progress=50)
task_manager.update_task(task_id, status="completed", progress=100)

# 获取任务信息
task = task_manager.get_task(task_id)
print(task.to_dict())
```

### 3.4 前端导出

```typescript
// 下载导出文件
async function exportOrders(format: 'csv' | 'xlsx' | 'pdf') {
  const response = await fetch(`/api/orders/export?format=${format}`)
  const blob = await response.blob()
  
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `orders_${new Date().toISOString().split('T')[0]}.${format}`
  a.click()
  window.URL.revokeObjectURL(url)
}

// 监听导出进度
async function monitorExportTask(taskId: string) {
  const interval = setInterval(async () => {
    const response = await fetch(`/api/export/tasks/${taskId}`)
    const task = await response.json()
    
    console.log(`导出进度: ${task.progress}%`)
    
    if (task.status === 'completed') {
      clearInterval(interval)
      downloadFile(task.file_path)
    } else if (task.status === 'failed') {
      clearInterval(interval)
      console.error('导出失败:', task.error_message)
    }
  }, 1000)
}
```

---

## 4. 集成步骤

### 4.1 后端集成

**1. 更新依赖**

```bash
pip install -r requirements.txt
```

**2. 在 main.py 中导入新模块**

```python
from app.websocket_manager import connection_manager
from app.advanced_search import AdvancedSearch
from app.export_service import OrderExporter
```

**3. 添加 WebSocket 端点**

```python
@app.websocket("/ws/{connection_id}")
async def websocket_endpoint(websocket: WebSocket, connection_id: str):
    # WebSocket 处理逻辑
    pass
```

**4. 添加搜索和导出端点**

```python
app.include_router(search_router)
app.include_router(export_router)
```

### 4.2 前端集成

**1. 创建 WebSocket 客户端**

```typescript
// lib/websocket.ts
import { WebSocketClient } from '@/lib/websocket'

export const wsClient = new WebSocketClient('client_' + Math.random())
```

**2. 在组件中使用**

```typescript
import { wsClient } from '@/lib/websocket'

useEffect(() => {
  wsClient.connect()
  return () => wsClient.disconnect()
}, [])
```

**3. 添加搜索功能**

```typescript
const [searchResults, setSearchResults] = useState([])

async function handleSearch(criteria: SearchCriteria) {
  const results = await searchOrders(criteria)
  setSearchResults(results.items)
}
```

---

## 5. 性能考虑

### 5.1 WebSocket 优化

- 连接池管理
- 消息队列
- 心跳检测
- 自动重连

### 5.2 搜索优化

- 查询缓存
- 索引优化
- 结果分页
- 异步处理

### 5.3 导出优化

- 流式处理
- 后台任务
- 压缩存储
- 进度跟踪

---

## 6. 常见问题

### Q1: WebSocket 连接超时怎么办？
A: 设置心跳检测和自动重连机制。

### Q2: 大数据导出太慢？
A: 使用后台任务（Celery）和流式处理。

### Q3: 搜索结果不准确？
A: 检查索引配置和查询条件。

---

**最后更新** - 2024 年

