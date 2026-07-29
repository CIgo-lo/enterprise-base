from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.deps import get_current_active_user, require_permission
from app.models import Config, User
from app.schemas.config import ConfigUpdate

router = APIRouter(prefix="/api/configs", tags=["configs"],
                   dependencies=[Depends(get_current_active_user)])


@router.get("")
async def list_configs(
    page: int = 1, page_size: int = 20,
    group: str = None, keyword: str = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_permission("config:list")),
):
    query = select(Config)
    count_query = select(func.count(Config.id))
    if group:
        query = query.where(Config.config_group == group)
        count_query = count_query.where(Config.config_group == group)
    if keyword:
        filter_clause = Config.config_key.contains(keyword)
        query = query.where(filter_clause)
        count_query = count_query.where(filter_clause)
    total = (await db.execute(count_query)).scalar()
    configs = (await db.execute(query.offset((page - 1) * page_size).limit(page_size))).scalars().all()
    items = []
    for c in configs:
        items.append({
            "id": c.id,
            "config_key": c.config_key,
            "config_value": c.config_value,
            "dict_type_code": c.dict_type_code,
            "config_group": c.config_group,
            "description": c.description,
            "created_at": c.created_at.isoformat(),
            "updated_at": c.updated_at.isoformat(),
        })
    return {"code": 200, "message": "success", "data": {"items": items, "total": total, "page": page, "page_size": page_size}}


@router.get("/{key}")
async def get_config(key: str, db: AsyncSession = Depends(get_db),
                      _: User = Depends(require_permission("config:list"))):
    result = await db.execute(select(Config).where(Config.config_key == key))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail="配置项不存在")
    return {"code": 200, "message": "success", "data": {
        "id": config.id,
        "config_key": config.config_key,
        "config_value": config.config_value,
        "dict_type_code": config.dict_type_code,
        "config_group": config.config_group,
        "description": config.description,
        "created_at": config.created_at.isoformat(),
        "updated_at": config.updated_at.isoformat(),
    }}


@router.put("/{key}")
async def update_config(key: str, req: ConfigUpdate, db: AsyncSession = Depends(get_db),
                         _: User = Depends(require_permission("config:edit"))):
    result = await db.execute(select(Config).where(Config.config_key == key))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(status_code=404, detail="配置项不存在")
    config.config_value = req.config_value
    await db.flush()
    return {"code": 200, "message": "更新成功", "data": None}


@router.get("/group/{group}")
async def get_configs_by_group(group: str, db: AsyncSession = Depends(get_db),
                                _: User = Depends(require_permission("config:list"))):
    result = await db.execute(
        select(Config).where(Config.config_group == group).order_by(Config.config_key)
    )
    configs = result.scalars().all()
    items = []
    for c in configs:
        items.append({
            "id": c.id,
            "config_key": c.config_key,
            "config_value": c.config_value,
            "dict_type_code": c.dict_type_code,
            "config_group": c.config_group,
            "description": c.description,
            "created_at": c.created_at.isoformat(),
            "updated_at": c.updated_at.isoformat(),
        })
    return {"code": 200, "message": "success", "data": items}
