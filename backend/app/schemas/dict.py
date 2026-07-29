from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class DictTypeBase(BaseModel):
    name: str = Field(..., max_length=100)
    code: str = Field(..., max_length=100)
    status: str = "active"
    description: Optional[str] = None


class DictTypeCreate(DictTypeBase):
    pass


class DictTypeUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None
    description: Optional[str] = None


class DictTypeResponse(DictTypeBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DictDataBase(BaseModel):
    dict_type_id: int
    label: str = Field(..., max_length=100)
    value: str = Field(..., max_length=100)
    css_class: Optional[str] = None
    is_default: bool = False
    sort: int = 0
    status: str = "active"


class DictDataCreate(DictDataBase):
    pass


class DictDataUpdate(BaseModel):
    label: Optional[str] = None
    value: Optional[str] = None
    css_class: Optional[str] = None
    is_default: Optional[bool] = None
    sort: Optional[int] = None
    status: Optional[str] = None


class DictDataResponse(DictDataBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
