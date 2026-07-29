from typing import Optional

from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Config(Base, TimestampMixin):
    __tablename__ = "sys_config"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    config_key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    config_value: Mapped[str] = mapped_column(String(500), nullable=False)
    dict_type_code: Mapped[Optional[str]] = mapped_column(String(100))
    config_group: Mapped[str] = mapped_column(String(50), default="system")
    description: Mapped[Optional[str]] = mapped_column(String(255))
