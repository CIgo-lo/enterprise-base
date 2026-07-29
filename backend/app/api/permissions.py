from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.core.deps import get_current_active_user, require_permission
from app.models import Permission
from app.schemas.permission import PermissionCreate, PermissionUpdate

router = APIRouter(prefix="/api/permissions", tags=["permissions"],
                   dependencies=[Depends(get_current_active_user)])


def build_tree(permissions: list[Permission], parent_id: int | None = None) -> list[dict]:
    tree = []
    for p in permissions:
        if p.parent_id == parent_id:
            node = {
                "id": p.id, "name": p.name, "code": p.code, "type": p.type,
                "parent_id": p.parent_id, "path": p.path, "component": p.component,
                "icon": p.icon, "visible": p.visible, "enable": p.enable, "sort": p.sort,
                "created_at": p.created_at.isoformat(), "updated_at": p.updated_at.isoformat(),
                "children": build_tree(permissions, p.id),
            }
            tree.append(node)
    return sorted(tree, key=lambda x: x["sort"])


@router.get("")
async def list_permissions(type: str = None, db: AsyncSession = Depends(get_db),
                            _ = Depends(require_permission("menu:list"))):
    query = select(Permission).order_by(Permission.sort)
    if type:
        query = query.where(Permission.type == type)
    perms = (await db.execute(query)).scalars().all()
    tree = build_tree(perms)
    return {"code": 200, "message": "success", "data": tree}


@router.post("")
async def create_permission(req: PermissionCreate, db: AsyncSession = Depends(get_db),
                             _ = Depends(require_permission("menu:create"))):
    result = await db.execute(select(Permission).where(Permission.code == req.code))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="权限编码已存在")
    if req.parent_id:
        parent = await db.get(Permission, req.parent_id)
        if not parent:
            raise HTTPException(status_code=400, detail="父级权限不存在")
    perm = Permission(**req.model_dump())
    db.add(perm); await db.flush(); await db.refresh(perm)
    return {"code": 200, "message": "创建成功", "data": {"id": perm.id}}


@router.put("/{perm_id}")
async def update_permission(perm_id: int, req: PermissionUpdate, db: AsyncSession = Depends(get_db),
                              _ = Depends(require_permission("menu:edit"))):
    perm = await db.get(Permission, perm_id)
    if not perm:
        raise HTTPException(status_code=404, detail="权限不存在")
    if req.code:
        result = await db.execute(select(Permission).where(Permission.code == req.code, Permission.id != perm_id))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="权限编码已存在")
    for k, v in req.model_dump(exclude_unset=True).items():
        setattr(perm, k, v)
    await db.flush()
    return {"code": 200, "message": "更新成功", "data": None}


@router.delete("/{perm_id}")
async def delete_permission(perm_id: int, db: AsyncSession = Depends(get_db),
                              _ = Depends(require_permission("menu:delete"))):
    perm = await db.get(Permission, perm_id)
    if not perm:
        raise HTTPException(status_code=404, detail="权限不存在")
    # 级联删除子节点
    children = (await db.execute(select(Permission).where(Permission.parent_id == perm_id))).scalars().all()
    for child in children:
        await db.delete(child)
    await db.delete(perm); await db.flush()
    return {"code": 200, "message": "删除成功", "data": None}


@router.put("/{perm_id}/sort")
async def update_sort(perm_id: int, sort: int = Query(...), db: AsyncSession = Depends(get_db),
                       _ = Depends(require_permission("menu:edit"))):
    perm = await db.get(Permission, perm_id)
    if not perm:
        raise HTTPException(status_code=404, detail="权限不存在")
    perm.sort = sort
    await db.flush()
    return {"code": 200, "message": "排序更新成功", "data": None}
