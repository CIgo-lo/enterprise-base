from typing import Optional

from sqlalchemy import String, Integer, Boolean, ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

role_permission = Table(
    "sys_role_permission", Base.metadata,
    Column("role_id", Integer, ForeignKey("sys_role.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("sys_permission.id", ondelete="CASCADE"), primary_key=True),
)


class Permission(Base, TimestampMixin):
    __tablename__ = "sys_permission"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    code: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)  # menu / button
    parent_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("sys_permission.id"))
    path: Mapped[Optional[str]] = mapped_column(String(200))
    component: Mapped[Optional[str]] = mapped_column(String(200))
    icon: Mapped[Optional[str]] = mapped_column(String(50))
    visible: Mapped[bool] = mapped_column(Boolean, default=True)
    enable: Mapped[bool] = mapped_column(Boolean, default=True)
    sort: Mapped[int] = mapped_column(Integer, default=0)

    parent: Mapped[Optional["Permission"]] = relationship(remote_side=[id], back_populates="children")
    children: Mapped[list["Permission"]] = relationship(back_populates="parent", order_by="Permission.sort")
    roles: Mapped[list["Role"]] = relationship(secondary=role_permission, back_populates="permissions")
