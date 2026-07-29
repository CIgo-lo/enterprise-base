from typing import Optional

from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Dept(Base, TimestampMixin):
    __tablename__ = "sys_dept"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[Optional[str]] = mapped_column(String(50), unique=True)
    company_id: Mapped[int] = mapped_column(Integer, ForeignKey("sys_company.id"), nullable=False)
    sort: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default="active")

    company: Mapped["Company"] = relationship(back_populates="depts")
    users: Mapped[list["User"]] = relationship(back_populates="dept")
