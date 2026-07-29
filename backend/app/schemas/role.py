from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RoleBase(BaseModel):
    name: str = Field(..., max_length=50)
    code: str = Field(..., max_length=50)
    description: Optional[str] = None
    sort: int = 0
    status: str = "active"


class RoleCreate(RoleBase):
    pass


class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    sort: Optional[int] = None
    status: Optional[str] = None


class RoleAssignPerms(BaseModel):
    permission_ids: list[int]


class RoleResponse(RoleBase):
    id: int
    created_at: datetime
    updated_at: datetime
    permission_ids: list[int] = []

    class Config:
        from_attributes = True
