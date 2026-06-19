from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Index, Enum as SQLEnum
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
import enum

Base = declarative_base()


# ============ 订单相关 ============

class OrderStatus(str, enum.Enum):
    FORWARDED = "已转发"
    RECEIVED = "已接单"
    PROCESSING = "处理中"
    COMPLETED = "已完成"
    SHIPPED = "已发货"
    CALLBACK = "已回调"
    FAILED = "失败"


class Order(Base):
    __tablename__ = "orders"
    
    order_id = Column(String(100), primary_key=True, index=True)
    a_msg_id = Column(Integer, nullable=True)
    source_group = Column(Integer, nullable=False, index=True)
    target_group = Column(Integer, nullable=False)
    latest_status = Column(String(50), default=OrderStatus.FORWARDED, index=True)
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # 关系
    logs = relationship("OrderLog", back_populates="order", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_orders_status_created", "latest_status", "created_at"),
        Index("idx_orders_groups", "source_group", "target_group"),
    )


class OrderLog(Base):
    __tablename__ = "order_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(String(100), ForeignKey("orders.order_id", ondelete="CASCADE"), index=True)
    event_type = Column(String(50), index=True)  # FORWARD / STATUS_REPLY
    status_type = Column(String(50))
    source_chat = Column(Integer)
    target_chat = Column(Integer)
    message_text = Column(Text)
    image_path = Column(String(500), nullable=True)
    timestamp = Column(DateTime, server_default=func.now(), index=True)
    
    # 关系
    order = relationship("Order", back_populates="logs")
    
    __table_args__ = (
        Index("idx_order_logs_oid_ts", "order_id", "timestamp"),
        Index("idx_order_logs_event", "event_type", "timestamp"),
    )


# ============ 用户与权限 ============

class Permission(Base):
    __tablename__ = "permissions"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(80), unique=True, nullable=False)
    description = Column(String(200))
    
    roles = relationship("Role", secondary="role_permissions", back_populates="permissions")


class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(200))
    created_at = Column(DateTime, server_default=func.now())
    
    users = relationship("User", secondary="user_roles", back_populates="roles")
    permissions = relationship("Permission", secondary="role_permissions", back_populates="roles")


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=True, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, index=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    last_login = Column(DateTime, nullable=True)
    
    roles = relationship("Role", secondary="user_roles", back_populates="users")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")


class UserRole(Base):
    __tablename__ = "user_roles"
    
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)


class RolePermission(Base):
    __tablename__ = "role_permissions"
    
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)
    permission_id = Column(Integer, ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True)


# ============ 群组管理 ============

class GroupMapping(Base):
    __tablename__ = "group_mappings"
    
    id = Column(Integer, primary_key=True)
    source_group = Column(Integer, unique=True, nullable=False, index=True)
    target_group = Column(Integer, nullable=False)
    description = Column(String(200))
    is_enabled = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


# ============ 系统配置 ============

class SystemConfig(Base):
    __tablename__ = "system_config"
    
    key = Column(String(100), primary_key=True)
    value = Column(Text)
    description = Column(String(200))
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


# ============ 审计日志 ============

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action = Column(String(100), index=True)  # CREATE_USER, DELETE_USER, TOGGLE_GROUP, etc.
    resource_type = Column(String(50))  # user, group, order, config
    resource_id = Column(String(100))
    detail = Column(Text)
    ip_address = Column(String(50), nullable=True)
    timestamp = Column(DateTime, server_default=func.now(), index=True)
    
    user = relationship("User", back_populates="audit_logs")
    
    __table_args__ = (
        Index("idx_audit_logs_user_ts", "user_id", "timestamp"),
        Index("idx_audit_logs_action", "action", "timestamp"),
    )
