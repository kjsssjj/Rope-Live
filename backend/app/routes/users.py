import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func, desc, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.schemas import (
    UserCreate,
    UserResponse,
    UserUpdate,
    PaginatedResponse,
    SuccessResponse,
)
from app.security import hash_password
from app.routes.auth import get_current_user
from db.models import User, Role
from db.database import get_db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/users", tags=["users"])


def require_superuser(current_user: User = Depends(get_current_user)):
    """检查超级用户权限"""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要超级用户权限",
        )
    return current_user


@router.get("", response_model=PaginatedResponse)
async def list_users(
    keyword: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    current_user: User = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    """获取用户列表"""
    
    filters = []
    
    if keyword:
        filters.append(User.username.ilike(f"%{keyword}%"))
    
    if is_active is not None:
        filters.append(User.is_active == is_active)
    
    # 计数
    count_query = select(func.count(User.id))
    if filters:
        count_query = count_query.where(and_(*filters))
    
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0
    
    # 分页查询
    query = select(User)
    if filters:
        query = query.where(and_(*filters))
    
    query = (
        query.options(selectinload(User.roles))
        .order_by(desc(User.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    
    result = await db.execute(query)
    users = result.unique().scalars().all()
    
    items = [UserResponse.from_orm(user) for user in users]
    total_pages = (total + page_size - 1) // page_size
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.post("", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    role_ids: Optional[List[int]] = Query(None),
    current_user: User = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    """创建新用户"""
    
    # 检查用户名是否已存在
    existing = await db.execute(
        select(User).where(User.username == user_data.username)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="用户名已存在",
        )
    
    user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        is_active=True,
    )
    
    # 添加角色
    if role_ids:
        roles_result = await db.execute(
            select(Role).where(Role.id.in_(role_ids))
        )
        roles = roles_result.scalars().all()
        user.roles.extend(roles)
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    logger.info(f"User created: {user.username} by {current_user.username}")
    
    return UserResponse.from_orm(user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取用户信息"""
    
    # 用户只能查看自己的信息，超级用户可查看所有
    if user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足",
        )
    
    result = await db.execute(
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.roles))
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    return UserResponse.from_orm(user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    role_ids: Optional[List[int]] = Query(None),
    current_user: User = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    """更新用户信息"""
    
    result = await db.execute(
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.roles))
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    if user_data.email:
        user.email = user_data.email
    
    if user_data.is_active is not None:
        user.is_active = user_data.is_active
    
    # 更新角色
    if role_ids is not None:
        user.roles.clear()
        roles_result = await db.execute(
            select(Role).where(Role.id.in_(role_ids))
        )
        roles = roles_result.scalars().all()
        user.roles.extend(roles)
    
    await db.commit()
    await db.refresh(user)
    
    logger.info(f"User updated: {user.username} by {current_user.username}")
    
    return UserResponse.from_orm(user)


@router.delete("/{user_id}", response_model=SuccessResponse)
async def delete_user(
    user_id: int,
    current_user: User = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    """删除用户"""
    
    # 防止删除自己
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无法删除自己",
        )
    
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    await db.delete(user)
    await db.commit()
    
    logger.info(f"User deleted: {user.username} by {current_user.username}")
    
    return SuccessResponse(message="用户删除成功")
