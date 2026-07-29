from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.core.deps import get_current_active_user, require_permission
from app.models import DictType, DictData, User
from app.schemas.dict import DictTypeCreate, DictTypeUpdate, DictDataCreate, DictDataUpdate

router = APIRouter(prefix="/api/dict", tags=["dict"])


@router.get("/types")
async def list_dict_types(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    keyword: str = "", status: str = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_permission("dict:list")),
):
    query = select(DictType).options(selectinload(DictType.items))
    count_query = select(func.count(DictType.id))
    if keyword:
        filter_clause = DictType.name.contains(keyword)
        query = query.where(filter_clause)
        count_query = count_query.where(filter_clause)
    if status:
        query = query.where(DictType.status == status)
        count_query = count_query.where(DictType.status == status)
    total = (await db.execute(count_query)).scalar()
    types = (await db.execute(query.offset((page - 1) * page_size).limit(page_size))).scalars().all()
    items = []
    for t in types:
        items.append({
            "id": t.id, "name": t.name, "code": t.code, "status": t.status,
            "description": t.description,
            "created_at": t.created_at.isoformat(), "updated_at": t.updated_at.isoformat(),
        })
    return {"code": 200, "message": "success", "data": {"items": items, "total": total, "page": page, "page_size": page_size}}


@router.post("/types")
async def create_dict_type(req: DictTypeCreate, db: AsyncSession = Depends(get_db),
                            _: User = Depends(require_permission("dict:create"))):
    result = await db.execute(select(DictType).where(DictType.code == req.code))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="字典编码已存在")
    dict_type = DictType(**req.model_dump())
    db.add(dict_type)
    await db.flush()
    await db.refresh(dict_type)
    return {"code": 200, "message": "创建成功", "data": {"id": dict_type.id}}


@router.put("/types/{type_id}")
async def update_dict_type(type_id: int, req: DictTypeUpdate, db: AsyncSession = Depends(get_db),
                            _: User = Depends(require_permission("dict:edit"))):
    result = await db.execute(select(DictType).where(DictType.id == type_id))
    dict_type = result.scalar_one_or_none()
    if not dict_type:
        raise HTTPException(status_code=404, detail="字典类型不存在")
    for k, v in req.model_dump(exclude_unset=True).items():
        setattr(dict_type, k, v)
    await db.flush()
    return {"code": 200, "message": "更新成功", "data": None}


@router.delete("/types/{type_id}")
async def delete_dict_type(type_id: int, db: AsyncSession = Depends(get_db),
                            _: User = Depends(require_permission("dict:delete"))):
    result = await db.execute(select(DictType).where(DictType.id == type_id))
    dict_type = result.scalar_one_or_none()
    if not dict_type:
        raise HTTPException(status_code=404, detail="字典类型不存在")
    await db.delete(dict_type)
    await db.flush()
    return {"code": 200, "message": "删除成功", "data": None}


@router.get("/types/{code}/data")
async def get_dict_data_by_code(code: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DictType).where(DictType.code == code).options(selectinload(DictType.items))
    )
    dict_type = result.scalar_one_or_none()
    if not dict_type:
        raise HTTPException(status_code=404, detail="字典类型不存在")
    items = []
    for item in dict_type.items:
        if item.status == "active":
            items.append({
                "id": item.id, "label": item.label, "value": item.value,
                "css_class": item.css_class, "is_default": item.is_default,
                "sort": item.sort, "status": item.status,
            })
    return {"code": 200, "message": "success", "data": items}


@router.get("/data")
async def list_dict_data(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    dict_type_id: int = None, keyword: str = "", status: str = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_permission("dict:list")),
):
    query = select(DictData)
    count_query = select(func.count(DictData.id))
    if dict_type_id:
        query = query.where(DictData.dict_type_id == dict_type_id)
        count_query = count_query.where(DictData.dict_type_id == dict_type_id)
    if keyword:
        filter_clause = DictData.label.contains(keyword)
        query = query.where(filter_clause)
        count_query = count_query.where(filter_clause)
    if status:
        query = query.where(DictData.status == status)
        count_query = count_query.where(DictData.status == status)
    query = query.order_by(DictData.sort)
    total = (await db.execute(count_query)).scalar()
    items = (await db.execute(query.offset((page - 1) * page_size).limit(page_size))).scalars().all()
    data_items = []
    for item in items:
        data_items.append({
            "id": item.id, "dict_type_id": item.dict_type_id, "label": item.label,
            "value": item.value, "css_class": item.css_class, "is_default": item.is_default,
            "sort": item.sort, "status": item.status,
            "created_at": item.created_at.isoformat(), "updated_at": item.updated_at.isoformat(),
        })
    return {"code": 200, "message": "success", "data": {"items": data_items, "total": total, "page": page, "page_size": page_size}}


@router.post("/data")
async def create_dict_data(req: DictDataCreate, db: AsyncSession = Depends(get_db),
                            _: User = Depends(require_permission("dict:create"))):
    result = await db.execute(select(DictType).where(DictType.id == req.dict_type_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="字典类型不存在")
    item = DictData(**req.model_dump())
    db.add(item)
    await db.flush()
    await db.refresh(item)
    return {"code": 200, "message": "创建成功", "data": {"id": item.id}}


@router.put("/data/{item_id}")
async def update_dict_data(item_id: int, req: DictDataUpdate, db: AsyncSession = Depends(get_db),
                            _: User = Depends(require_permission("dict:edit"))):
    result = await db.execute(select(DictData).where(DictData.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="字典项不存在")
    for k, v in req.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    await db.flush()
    return {"code": 200, "message": "更新成功", "data": None}


@router.delete("/data/{item_id}")
async def delete_dict_data(item_id: int, db: AsyncSession = Depends(get_db),
                            _: User = Depends(require_permission("dict:delete"))):
    result = await db.execute(select(DictData).where(DictData.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="字典项不存在")
    await db.delete(item)
    await db.flush()
    return {"code": 200, "message": "删除成功", "data": None}
