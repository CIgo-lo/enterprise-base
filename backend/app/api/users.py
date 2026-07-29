from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.core.deps import get_current_active_user, require_permission
from app.core.security import hash_password
from app.models import User, Role
from app.schemas.user import UserCreate, UserUpdate, UserUpdateRoles, UserResponse
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/api/users", tags=["users"],
                   dependencies=[Depends(get_current_active_user)])


@router.get("")
async def list_users(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    keyword: str = "", dept_id: int = None, status: str = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_permission("user:list")),
):
    query = select(User).options(selectinload(User.roles))
    count_query = select(func.count(User.id))

    if keyword:
        filter_clause = or_(User.username.contains(keyword), User.real_name.contains(keyword),
                            User.email.contains(keyword), User.phone.contains(keyword))
        query = query.where(filter_clause)
        count_query = count_query.where(filter_clause)
    if dept_id:
        query = query.where(User.dept_id == dept_id)
        count_query = count_query.where(User.dept_id == dept_id)
    if status:
        query = query.where(User.status == status)
        count_query = count_query.where(User.status == status)

    total = (await db.execute(count_query)).scalar()
    users = (await db.execute(query.offset((page - 1) * page_size).limit(page_size))).scalars().all()

    items = []
    for u in users:
        items.append({
            "id": u.id, "username": u.username, "real_name": u.real_name,
            "email": u.email, "phone": u.phone, "avatar": u.avatar,
            "dept_id": u.dept_id, "status": u.status,
            "last_login": u.last_login.isoformat() if u.last_login else None,
            "created_at": u.created_at.isoformat(), "updated_at": u.updated_at.isoformat(),
            "roles": [{"id": r.id, "name": r.name, "code": r.code} for r in u.roles],
        })
    return {"code": 200, "message": "success", "data": {"items": items, "total": total, "page": page, "page_size": page_size}}


@router.post("")
async def create_user(req: UserCreate, db: AsyncSession = Depends(get_db),
                       _: User = Depends(require_permission("user:create"))):
    result = await db.execute(select(User).where(User.username == req.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = User(username=req.username, password=hash_password(req.password),
                real_name=req.real_name, email=req.email, phone=req.phone,
                dept_id=req.dept_id, status=req.status)
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return {"code": 200, "message": "创建成功", "data": {"id": user.id}}


@router.get("/{user_id}")
async def get_user(user_id: int, db: AsyncSession = Depends(get_db),
                    _: User = Depends(require_permission("user:list"))):
    result = await db.execute(select(User).where(User.id == user_id).options(selectinload(User.roles)))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return {"code": 200, "message": "success", "data": {
        "id": user.id, "username": user.username, "real_name": user.real_name,
        "email": user.email, "phone": user.phone, "avatar": user.avatar,
        "dept_id": user.dept_id, "status": user.status,
        "last_login": user.last_login.isoformat() if user.last_login else None,
        "created_at": user.created_at.isoformat(), "updated_at": user.updated_at.isoformat(),
        "roles": [{"id": r.id, "name": r.name, "code": r.code} for r in user.roles],
    }}


@router.put("/{user_id}")
async def update_user(user_id: int, req: UserUpdate, db: AsyncSession = Depends(get_db),
                       _: User = Depends(require_permission("user:edit"))):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    update_data = req.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(user, k, v)
    await db.flush()
    return {"code": 200, "message": "更新成功", "data": None}


@router.delete("/{user_id}")
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db),
                       _: User = Depends(require_permission("user:delete"))):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    await db.delete(user)
    await db.flush()
    return {"code": 200, "message": "删除成功", "data": None}


@router.put("/{user_id}/status")
async def update_user_status(user_id: int, status_val: str = Query(...),
                              db: AsyncSession = Depends(get_db),
                              _: User = Depends(require_permission("user:edit"))):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.status = status_val
    await db.flush()
    return {"code": 200, "message": "状态更新成功", "data": None}


@router.put("/{user_id}/roles")
async def assign_roles(user_id: int, req: UserUpdateRoles, db: AsyncSession = Depends(get_db),
                        _: User = Depends(require_permission("user:assign-role"))):
    result = await db.execute(select(User).where(User.id == user_id).options(selectinload(User.roles)))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    roles_result = await db.execute(select(Role).where(Role.id.in_(req.role_ids)))
    user.roles = roles_result.scalars().all()
    await db.flush()
    return {"code": 200, "message": "角色分配成功", "data": None}
