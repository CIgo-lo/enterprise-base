from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    hash_password, verify_password, create_access_token,
    create_refresh_token, decode_token, add_to_blacklist,
)
from app.core.deps import get_current_active_user, bearer_scheme
from app.models import User, LoginLog
from app.schemas.auth import (
    LoginRequest, RegisterRequest,
    RefreshRequest, ChangePasswordRequest,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
async def login(req: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == req.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(req.password, user.password):
        if user:
            log = LoginLog(
                user_id=user.id, username=req.username,
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
                status="failed", message="用户名或密码错误",
            )
            db.add(log)
            await db.flush()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")

    if user.status != "active":
        log = LoginLog(
            user_id=user.id, username=req.username,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
            status="failed", message="用户已被停用",
        )
        db.add(log)
        await db.flush()
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="用户已被停用")

    permissions = []
    for role in user.roles:
        if role.status == "active":
            for perm in role.permissions:
                permissions.append(perm.code)

    token_data = {"sub": str(user.id), "username": user.username, "permissions": permissions}

    user.last_login = datetime.utcnow()
    log = LoginLog(
        user_id=user.id, username=req.username,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        status="success",
    )
    db.add(log)
    await db.flush()

    return {
        "code": 200, "message": "登录成功",
        "data": {
            "access_token": create_access_token(token_data),
            "refresh_token": create_refresh_token(token_data),
            "token_type": "bearer",
        },
    }


@router.post("/register")
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == req.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在")

    user = User(
        username=req.username,
        password=hash_password(req.password),
        real_name=req.real_name,
        email=req.email,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return {"code": 200, "message": "注册成功", "data": {"id": user.id, "username": user.username}}


@router.get("/me")
async def get_me(user: User = Depends(get_current_active_user)):
    permissions = []
    roles_data = []
    for role in user.roles:
        if role.status == "active":
            roles_data.append({"id": role.id, "name": role.name, "code": role.code})
            for perm in role.permissions:
                permissions.append(perm.code)
    return {
        "code": 200, "message": "success",
        "data": {
            "id": user.id, "username": user.username, "real_name": user.real_name,
            "email": user.email, "phone": user.phone, "avatar": user.avatar,
            "dept_id": user.dept_id, "status": user.status,
            "roles": roles_data,
            "permissions": list(set(permissions)),
        },
    }


@router.post("/logout")
async def logout(
    user: User = Depends(get_current_active_user),
    credentials=Depends(bearer_scheme),
):
    if credentials:
        add_to_blacklist(credentials.credentials)
    return {"code": 200, "message": "已退出登录", "data": None}


@router.get("/refresh")
async def refresh(request: Request):
    auth_header = request.headers.get("authorization", "")
    token = auth_header.replace("Bearer ", "")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未提供刷新令牌")
    payload = decode_token(token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的刷新令牌")
    new_payload = {
        "sub": payload["sub"],
        "username": payload.get("username", ""),
        "permissions": payload.get("permissions", []),
    }
    return {
        "code": 200, "message": "success",
        "data": {"access_token": create_access_token(new_payload), "token_type": "bearer"},
    }


@router.put("/password")
async def change_password(req: ChangePasswordRequest, user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    if not verify_password(req.old_password, user.password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="原密码错误")
    user.password = hash_password(req.new_password)
    db.add(user)
    await db.flush()
    return {"code": 200, "message": "密码修改成功", "data": None}
