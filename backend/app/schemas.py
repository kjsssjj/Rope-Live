from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, validator, EmailStr
import re


# ============ 用户相关 ============

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: Optional[EmailStr] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)
    
    @validator("password")
    def validate_password(cls, v):
        if not re.search(r"[A-Z]", v):
            raise ValueError("密码必须包含大写字母")
        if not re.search(r"[a-z]", v):
            raise ValueError("密码必须包含小写字母")
        if not re.search(r"[0-9]", v):
            raise ValueError("密码必须包含数字")
        return v


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_superuser: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    roles: List["RoleResponse"] = []
    
    class Config:
        from_attributes = True


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


# ============ 角色权限 ============

class PermissionResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    
    class Config:
        from_attributes = True


class RoleResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    permissions: List[PermissionResponse] = []
    
    class Config:
        from_attributes = True


class RoleCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=50)
    description: Optional[str] = None
    permission_ids: List[int] = []


# ============ 认证 ============

class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int


class TokenRefreshRequest(BaseModel):
    refresh_token: str


# ============ 订单相关 ============

class OrderLogResponse(BaseModel):
    id: int
    event_type: str
    status_type: str
    source_chat: int
    target_chat: int
    message_text: Optional[str] = None
    image_path: Optional[str] = None
    timestamp: datetime
    
    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    order_id: str
    a_msg_id: Optional[int] = None
    source_group: int
    target_group: int
    latest_status: str
    created_at: datetime
    updated_at: datetime
    logs: List[OrderLogResponse] = []
    
    class Config:
        from_attributes = True


class OrderSearchRequest(BaseModel):
    keyword: Optional[str] = None
    status: Optional[str] = None
    source_group: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    page: int = Field(1, ge=1)
    page_size: int = Field(50, ge=1, le=500)


class OrderStatsResponse(BaseModel):
    total_orders: int
    today_orders: int
    total_by_status: dict
    avg_processing_time: float


# ============ 群组映射 ============

class GroupMappingCreate(BaseModel):
    source_group: int
    target_group: int
    description: Optional[str] = None


class GroupMappingUpdate(BaseModel):
    target_group: Optional[int] = None
    description: Optional[str] = None
    is_enabled: Optional[bool] = None


class GroupMappingResponse(BaseModel):
    id: int
    source_group: int
    target_group: int
    description: Optional[str] = None
    is_enabled: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============ 系统配置 ============

class SystemConfigUpdate(BaseModel):
    key: str
    value: str
    description: Optional[str] = None


class SystemConfigResponse(BaseModel):
    key: str
    value: str
    description: Optional[str] = None
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============ 审计日志 ============

class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    action: str
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    detail: Optional[str] = None
    ip_address: Optional[str] = None
    timestamp: datetime
    user: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True


# ============ 分页响应 ============

class PaginatedResponse(BaseModel):
    items: List
    total: int
    page: int
    page_size: int
    total_pages: int


# ============ 通用响应 ============

class SuccessResponse(BaseModel):
    success: bool = True
    message: str = "操作成功"
    data: Optional[dict] = None


class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    error_code: Optional[str] = None
