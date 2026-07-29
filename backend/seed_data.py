from app.core.database import async_session_factory
from app.core.security import hash_password
from app.models import (
    User, Role, Permission, Company, Dept,
    DictType, DictData, Config,
)


async def seed():
    async with async_session_factory() as db:
        # 检查是否已初始化
        from sqlalchemy import select, func
        count = (await db.execute(select(func.count(User.id)))).scalar()
        if count > 0:
            print("Seed data already exists, skipping.", flush=True)
            return

        # 1. 公司 & 部门
        company = Company(name="默认公司", code="default", status="active", sort=0)
        db.add(company)
        await db.flush()
        dept = Dept(name="默认部门", code="default", company_id=company.id, status="active")
        db.add(dept)
        await db.flush()

        # 2. 权限树
        perms_data = [
            # (name, code, type, parent_index, path, icon)
            ("系统管理", "system", "menu", None, None, "Setting"),
            ("用户管理", "system:user", "menu", "system", "/system/user", "User"),
            ("用户列表", "user:list", "button", "system:user", None, None),
            ("新增用户", "user:create", "button", "system:user", None, None),
            ("编辑用户", "user:edit", "button", "system:user", None, None),
            ("删除用户", "user:delete", "button", "system:user", None, None),
            ("导出用户", "user:export", "button", "system:user", None, None),
            ("分配角色", "user:assign-role", "button", "system:user", None, None),
            ("角色管理", "system:role", "menu", "system", "/system/role", "UserFilled"),
            ("角色列表", "role:list", "button", "system:role", None, None),
            ("新增角色", "role:create", "button", "system:role", None, None),
            ("编辑角色", "role:edit", "button", "system:role", None, None),
            ("删除角色", "role:delete", "button", "system:role", None, None),
            ("分配权限", "role:assign-perm", "button", "system:role", None, None),
            ("菜单管理", "system:menu", "menu", "system", "/system/menu", "Menu"),
            ("菜单列表", "menu:list", "button", "system:menu", None, None),
            ("新增菜单", "menu:create", "button", "system:menu", None, None),
            ("编辑菜单", "menu:edit", "button", "system:menu", None, None),
            ("删除菜单", "menu:delete", "button", "system:menu", None, None),
            ("数据字典", "dict", "menu", None, "/dict", "Notebook"),
            ("字典列表", "dict:list", "button", "dict", None, None),
            ("新增字典", "dict:create", "button", "dict", None, None),
            ("编辑字典", "dict:edit", "button", "dict", None, None),
            ("删除字典", "dict:delete", "button", "dict", None, None),
            ("系统配置", "config", "menu", None, "/config", "Tools"),
            ("配置列表", "config:list", "button", "config", None, None),
            ("编辑配置", "config:edit", "button", "config", None, None),
        ]

        perm_map = {}
        sort_idx = 0
        for name, code, ptype, parent_code, path, icon in perms_data:
            sort_idx += 1
            perm = Permission(
                name=name, code=code, type=ptype,
                parent_id=None if parent_code is None else perm_map.get(parent_code),
                path=path, component=None, icon=icon,
                visible=True, enable=True, sort=sort_idx,
            )
            db.add(perm)
            await db.flush()
            perm_map[code] = perm.id

        # 3. 角色 - set permissions before flush to avoid async lazy-load
        admin_role = Role(name="超级管理员", code="admin", description="拥有所有权限", sort=0)
        operator_role = Role(name="操作员", code="operator", description="拥有大部分业务权限", sort=1)
        viewer_role = Role(name="查看者", code="viewer", description="仅查看权限", sort=2)

        all_perms = (await db.execute(select(Permission))).scalars().all()

        # 超级管理员获得所有权限
        admin_role.permissions = all_perms
        # 操作员获得非管理的权限（不含 user:delete, role:*, menu:*）
        operator_perms = [p for p in all_perms if p.code not in
                          {"user:delete", "role:create", "role:edit", "role:delete", "role:assign-perm",
                           "menu:create", "menu:edit", "menu:delete"}]
        operator_role.permissions = operator_perms
        # 查看者仅获得 list 类权限
        viewer_perms = [p for p in all_perms if p.code.endswith(":list") or p.code in {"dict", "config"}]
        viewer_role.permissions = viewer_perms

        db.add(admin_role)
        db.add(operator_role)
        db.add(viewer_role)
        await db.flush()

        # 4. 管理员用户
        admin_user = User(
            username="admin", password=hash_password("admin123"),
            real_name="系统管理员", email="admin@example.com",
            dept_id=dept.id, status="active",
        )
        admin_user.roles = [admin_role]
        db.add(admin_user)

        # 5. 字典类型 + 字典项
        dict_seeds = {
            "sys_page_size": [("10条", "10", 1), ("20条", "20", 2, True), ("50条", "50", 3), ("100条", "100", 4)],
            "sys_security_level": [("低", "low", 1), ("中", "medium", 2, True), ("高", "high", 3), ("最高", "critical", 4)],
            "sys_user_status": [("正常", "active", 1, "success"), ("停用", "disabled", 2, "danger"), ("锁定", "locked", 3, "warning")],
            "sys_yes_no": [("是", "1", 1, True), ("否", "0", 2)],
            "project_status": [("规划中", "planning", 1), ("进行中", "in_progress", 2), ("已上线", "online", 3), ("已归档", "archived", 4)],
        }

        for type_code, items in dict_seeds.items():
            dt = DictType(name=type_code, code=type_code, status="active")
            db.add(dt)
            await db.flush()
            for item in items:
                label, value, sort = item[0], item[1], item[2]
                is_default = len(item) > 3 and item[3] is True
                css_class = item[-1] if isinstance(item[-1], str) and item[-1] not in (True, False) else None
                dd = DictData(dict_type_id=dt.id, label=label, value=value,
                              is_default=is_default, css_class=css_class, sort=sort)
                db.add(dd)

        # 6. 系统配置
        configs = [
            ("system.name", "企业管理平台", None, "system"),
            ("system.page_size", "20", "sys_page_size", "ui"),
            ("system.security_level", "medium", "sys_security_level", "security"),
        ]
        for key, val, dtype, group in configs:
            c = Config(config_key=key, config_value=val, dict_type_code=dtype, config_group=group)
            db.add(c)

        await db.commit()
        print("Seed data initialized successfully!", flush=True)
        print(f"  Admin account: admin / admin123", flush=True)
        print(f"  Default company: {company.name}", flush=True)
        print(f"  Roles: admin, operator, viewer", flush=True)
        print(f"  Permissions: {len(all_perms)} items", flush=True)
