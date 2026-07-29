from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.core.deps import get_current_active_user, require_permission
from app.models import Role, Permission, User
from app.schemas.role import RoleCreate, RoleUpdate, RoleAssignPerms

router = APIRouter(prefix="/api/roles", tags=["roles"],
                   dependencies=[Depends(get_current_active_user)])


@router.get("")
async def list_roles(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    keyword: str = "", db: AsyncSession = Depends(get_db),
    _: User = Depends(require_permission("role:list")),
):
    query = select(Role).options(selectinload(Role.permissions))
    count_query = select(func.count(Role.id))
    if keyword:
        query = query.where(Role.name.contains(keyword))
        count_query = count_query.where(Role.name.contains(keyword))
    total = (await db.execute(count_query)).scalar()
    roles = (await db.execute(query.offset((page - 1) * page_size).limit(page_size))).scalars().all()
    items = []
    for r in roles:
        items.append({
            "id": r.id, "name": r.name, "code": r.code, "description": r.description,
            "status": r.status, "sort": r.sort,
            "created_at": r.created_at.isoformat(), "updated_at": r.updated_at.isoformat(),
            "permission_ids": [p.id for p in r.permissions],
        })
    return {"code": 200, "message": "success", "data": {"items": items, "total": total, "page": page, "page_size": page_size}}


@router.post("")
async def create_role(req: RoleCreate, db: AsyncSession = Depends(get_db),
                       _: User = Depends(require_permission("role:create"))):
    result = await db.execute(select(Role).where(Role.code == req.code))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="角色编码已存在")
    role = Role(**req.model_dump())
    db.add(role)
    await db.flush()
    await db.refresh(role)
    return {"code": 200, "message": "创建成功", "data": {"id": role.id}}


@router.get("/{role_id}")
async def get_role(role_id: int, db: AsyncSession = Depends(get_db),
                    _: User = Depends(require_permission("role:list"))):
    result = await db.execute(select(Role).where(Role.id == role_id).options(selectinload(Role.permissions)))
    role = result.scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    return {"code": 200, "message": "success", "data": {
        "id": role.id, "name": role.name, "code": role.code,
        "description": role.description, "status": role.status, "sort": role.sort,
        "created_at": role.created_at.isoformat(), "updated_at": role.updated_at.isoformat(),
        "permission_ids": [p.id for p in role.permissions],
    }}


@router.put("/{role_id}")
async def update_role(role_id: int, req: RoleUpdate, db: AsyncSession = Depends(get_db),
                       _: User = Depends(require_permission("role:edit"))):
    result = await db.execute(select(Role).where(Role.id == role_id))
    role = result.scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    for k, v in req.model_dump(exclude_unset=True).items():
        setattr(role, k, v)
    await db.flush()
    return {"code": 200, "message": "更新成功", "data": None}


@router.delete("/{role_id}")
async def delete_role(role_id: int, db: AsyncSession = Depends(get_db),
                       _: User = Depends(require_permission("role:delete"))):
    result = await db.execute(select(Role).where(Role.id == role_id))
    role = result.scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    await db.delete(role)
    await db.flush()
    return {"code": 200, "message": "删除成功", "data": None}


@router.put("/{role_id}/permissions")
async def assign_permissions(role_id: int, req: RoleAssignPerms, db: AsyncSession = Depends(get_db),
                              _: User = Depends(require_permission("role:assign-perm"))):
    result = await db.execute(select(Role).where(Role.id == role_id).options(selectinload(Role.permissions)))
    role = result.scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    perms_result = await db.execute(select(Permission).where(Permission.id.in_(req.permission_ids)))
    role.permissions = perms_result.scalars().all()
    await db.flush()
    return {"code": 200, "message": "权限分配成功", "data": None}
