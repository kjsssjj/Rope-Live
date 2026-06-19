"""初始化数据库和默认数据"""
import asyncio
import os
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import async_session_maker, init_db
from db.models import Permission, Role, User
from app.security import hash_password


async def init_permissions():
    """初始化权限"""
    permissions_data = [
        ("view_dashboard", "查看仪表板"),
        ("view_logs", "查看日志"),
        ("manage_users", "管理用户"),
        ("manage_groups", "管理群组映射"),
        ("system_config", "系统配置"),
        ("export_data", "导出数据"),
        ("view_analytics", "查看分析"),
    ]
    
    async with async_session_maker() as session:
        for name, description in permissions_data:
            existing = await session.execute(
                select(Permission).where(Permission.name == name)
            )
            if not existing.scalar_one_or_none():
                permission = Permission(name=name, description=description)
                session.add(permission)
        
        await session.commit()


async def init_roles():
    """初始化角色"""
    async with async_session_maker() as session:
        # 获取所有权限
        result = await session.execute(select(Permission))
        all_permissions = result.scalars().all()
        
        # 超级管理员 - 拥有所有权限
        admin_role = await session.execute(
            select(Role).where(Role.name == "admin")
        )
        if not admin_role.scalar_one_or_none():
            admin = Role(
                name="admin",
                description="超级管理员，拥有所有权限",
            )
            admin.permissions = all_permissions
            session.add(admin)
        
        # 运营人员 - 查看和管理权限
        operator_result = await session.execute(
            select(Role).where(Role.name == "operator")
        )
        if not operator_result.scalar_one_or_none():
            operator = Role(
                name="operator",
                description="运营人员，可查看和管理订单",
            )
            # 关联权限
            perms = await session.execute(
                select(Permission).where(
                    Permission.name.in_([
                        "view_dashboard",
                        "view_logs",
                        "manage_groups",
                        "export_data",
                        "view_analytics",
                    ])
                )
            )
            operator.permissions = perms.scalars().all()
            session.add(operator)
        
        # 观察员 - 只读权限
        viewer_result = await session.execute(
            select(Role).where(Role.name == "viewer")
        )
        if not viewer_result.scalar_one_or_none():
            viewer = Role(
                name="viewer",
                description="观察员，仅读权限",
            )
            # 关联权限
            perms = await session.execute(
                select(Permission).where(
                    Permission.name.in_([
                        "view_dashboard",
                        "view_logs",
                        "view_analytics",
                    ])
                )
            )
            viewer.permissions = perms.scalars().all()
            session.add(viewer)
        
        await session.commit()


async def init_admin_user():
    """创建默认管理员用户"""
    async with async_session_maker() as session:
        existing = await session.execute(
            select(User).where(User.username == "admin")
        )
        if not existing.scalar_one_or_none():
            # 获取管理员角色
            admin_role_result = await session.execute(
                select(Role).where(Role.name == "admin")
            )
            admin_role = admin_role_result.scalar_one()
            
            admin_user = User(
                username="admin",
                email="admin@example.com",
                password_hash=hash_password("admin123"),  # 默认密码
                is_active=True,
                is_superuser=True,
            )
            admin_user.roles.append(admin_role)
            session.add(admin_user)
            await session.commit()
            print("✅ 默认管理员用户已创建 (username: admin, password: admin123)")
        else:
            print("✅ 管理员用户已存在")


async def main():
    """执行所有初始化"""
    print("🔄 初始化数据库...")
    await init_db()
    print("✅ 数据库表已创建")
    
    print("🔄 初始化权限...")
    await init_permissions()
    print("✅ 权限已初始化")
    
    print("🔄 初始化角色...")
    await init_roles()
    print("✅ 角色已初始化")
    
    print("🔄 创建默认管理员...")
    await init_admin_user()
    print("✅ 默认管理员已创建")
    
    print("\n✨ 数据库初始化完成！")


if __name__ == "__main__":
    asyncio.run(main())
