from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PermissionBase(BaseModel):
    name: str = Field(..., max_length=50)
    code: str = Field(..., max_length=100)
    type: str = Field(..., pattern="^(menu|button)$")
    parent_id: Optional[int] = None
    path: Optional[str] = None
    component: Optional[str] = None
    icon: Optional[str] = None
    visible: bool = True
    enable: bool = True
    sort: int = 0


class PermissionCreate(PermissionBase):
    pass


class PermissionUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    parent_id: Optional[int] = None
    path: Optional[str] = None
    component: Optional[str] = None
    icon: Optional[str] = None
    visible: Optional[bool] = None
    enable: Optional[bool] = None
    sort: Optional[int] = None


class SortUpdate(BaseModel):
    sort: int


class PermissionResponse(PermissionBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PermissionTreeNode(PermissionResponse):
    children: list["PermissionTreeNode"] = []
