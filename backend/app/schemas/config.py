from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ConfigBase(BaseModel):
    config_key: str = Field(..., max_length=100)
    config_value: str = Field(..., max_length=500)
    dict_type_code: Optional[str] = None
    config_group: str = "system"
    description: Optional[str] = None


class ConfigUpdate(BaseModel):
    config_value: str = Field(..., max_length=500)


class ConfigResponse(ConfigBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
