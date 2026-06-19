"""WebSocket 管理器 - 处理实时推送"""

import json
import logging
from typing import Set, Dict, Any, Callable
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class EventType(str, Enum):
    """WebSocket 事件类型"""
    ORDER_CREATED = "order_created"
    ORDER_UPDATED = "order_updated"
    ORDER_COMPLETED = "order_completed"
    STATUS_CHANGED = "status_changed"
    SYSTEM_NOTIFICATION = "system_notification"
    PERFORMANCE_ALERT = "performance_alert"
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"


class ConnectionManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        self.active_connections: Dict[str, Set[Any]] = {}
        self.user_connections: Dict[str, str] = {}  # user_id -> connection_id
        self.event_history: list[Dict] = []
        self.max_history = 100

    async def connect(self, connection_id: str, websocket, user_id: str = None):
        """建立连接"""
        if connection_id not in self.active_connections:
            self.active_connections[connection_id] = set()
        
        self.active_connections[connection_id].add(websocket)
        if user_id:
            self.user_connections[user_id] = connection_id
        
        logger.info(f"WebSocket 连接建立: {connection_id} (用户: {user_id})")

    async def disconnect(self, connection_id: str, websocket):
        """断开连接"""
        if connection_id in self.active_connections:
            self.active_connections[connection_id].discard(websocket)
            if not self.active_connections[connection_id]:
                del self.active_connections[connection_id]
        
        # 清理用户连接映射
        user_id = next((uid for uid, cid in self.user_connections.items() if cid == connection_id), None)
        if user_id:
            del self.user_connections[user_id]
        
        logger.info(f"WebSocket 连接断开: {connection_id}")

    async def broadcast(self, message: Dict[str, Any], except_connection: str = None):
        """广播消息给所有连接"""
        message_json = json.dumps(message, default=str)
        disconnected = []

        for connection_id, websockets in self.active_connections.items():
            if except_connection and connection_id == except_connection:
                continue

            for websocket in websockets:
                try:
                    await websocket.send_text(message_json)
                except Exception as e:
                    logger.error(f"广播消息失败 ({connection_id}): {e}")
                    disconnected.append((connection_id, websocket))

        # 清理断开的连接
        for connection_id, websocket in disconnected:
            await self.disconnect(connection_id, websocket)

    async def send_to_user(self, user_id: str, message: Dict[str, Any]):
        """发送消息给特定用户"""
        if user_id not in self.user_connections:
            logger.warning(f"用户未连接: {user_id}")
            return

        connection_id = self.user_connections[user_id]
        message_json = json.dumps(message, default=str)

        for websocket in self.active_connections.get(connection_id, []):
            try:
                await websocket.send_text(message_json)
            except Exception as e:
                logger.error(f"发送消息失败 ({user_id}): {e}")
                await self.disconnect(connection_id, websocket)

    async def send_to_connection(self, connection_id: str, message: Dict[str, Any]):
        """发送消息给特定连接"""
        if connection_id not in self.active_connections:
            logger.warning(f"连接不存在: {connection_id}")
            return

        message_json = json.dumps(message, default=str)

        for websocket in self.active_connections[connection_id]:
            try:
                await websocket.send_text(message_json)
            except Exception as e:
                logger.error(f"发送消息失败 ({connection_id}): {e}")
                await self.disconnect(connection_id, websocket)

    def add_event(self, event_type: EventType, data: Dict[str, Any], user_id: str = None):
        """记录事件到历史"""
        event = {
            "type": event_type,
            "data": data,
            "user_id": user_id,
            "timestamp": datetime.now().isoformat(),
        }
        self.event_history.append(event)

        # 保持历史大小
        if len(self.event_history) > self.max_history:
            self.event_history.pop(0)

    def get_event_history(self, limit: int = 50):
        """获取事件历史"""
        return self.event_history[-limit:]

    def get_connection_stats(self):
        """获取连接统计"""
        total_connections = sum(len(ws) for ws in self.active_connections.values())
        total_rooms = len(self.active_connections)

        return {
            "total_connections": total_connections,
            "total_users": len(self.user_connections),
            "active_rooms": total_rooms,
            "event_history_size": len(self.event_history),
        }


# 全局连接管理器实例
connection_manager = ConnectionManager()


# 事件发布函数
async def publish_order_event(
    event_type: EventType,
    order_id: str,
    status: str = None,
    user_id: str = None,
    **kwargs
):
    """发布订单事件"""
    message = {
        "type": "order_event",
        "event": event_type,
        "order_id": order_id,
        "status": status,
        "timestamp": datetime.now().isoformat(),
        **kwargs,
    }

    connection_manager.add_event(event_type, {"order_id": order_id, "status": status, **kwargs}, user_id)
    await connection_manager.broadcast(message)


async def publish_system_notification(
    title: str,
    message: str,
    severity: str = "info",
    user_id: str = None,
):
    """发布系统通知"""
    payload = {
        "type": "notification",
        "title": title,
        "message": message,
        "severity": severity,
        "timestamp": datetime.now().isoformat(),
    }

    connection_manager.add_event(EventType.SYSTEM_NOTIFICATION, payload, user_id)

    if user_id:
        await connection_manager.send_to_user(user_id, payload)
    else:
        await connection_manager.broadcast(payload)


async def publish_performance_alert(
    metric_name: str,
    current_value: float,
    threshold: float,
    severity: str = "warning",
):
    """发布性能告警"""
    message = {
        "type": "performance_alert",
        "metric": metric_name,
        "current_value": current_value,
        "threshold": threshold,
        "severity": severity,
        "timestamp": datetime.now().isoformat(),
    }

    connection_manager.add_event(EventType.PERFORMANCE_ALERT, message)
    await connection_manager.broadcast(message)


async def publish_user_status(
    user_id: str,
    status: str,  # "online" or "offline"
):
    """发布用户状态变化"""
    event_type = EventType.USER_LOGIN if status == "online" else EventType.USER_LOGOUT

    message = {
        "type": "user_status",
        "user_id": user_id,
        "status": status,
        "timestamp": datetime.now().isoformat(),
    }

    connection_manager.add_event(event_type, {"user_id": user_id, "status": status})
    await connection_manager.broadcast(message)
