from typing import Optional

from sqlalchemy import String, Integer, Boolean, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class DashboardCard(Base, TimestampMixin):
    __tablename__ = "sys_dashboard_card"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    component_name: Mapped[str] = mapped_column(String(100), nullable=False)
    default_order: Mapped[int] = mapped_column(Integer, default=0)
    default_visible: Mapped[bool] = mapped_column(Boolean, default=True)
    module: Mapped[str] = mapped_column(String(50), default="system")
    icon: Mapped[Optional[str]] = mapped_column(String(50))
    refresh_interval: Mapped[int] = mapped_column(Integer, default=0)
    config_schema: Mapped[Optional[str]] = mapped_column(Text)

    user_layouts: Mapped[list["DashboardUserLayout"]] = relationship(back_populates="card")


class DashboardUserLayout(Base, TimestampMixin):
    __tablename__ = "sys_dashboard_user_layout"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("sys_user.id"), nullable=False)
    card_id: Mapped[int] = mapped_column(Integer, ForeignKey("sys_dashboard_card.id"), nullable=False)
    visible: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    grid_x: Mapped[int] = mapped_column(Integer, default=0)
    grid_y: Mapped[int] = mapped_column(Integer, default=0)
    grid_w: Mapped[int] = mapped_column(Integer, default=4)
    grid_h: Mapped[int] = mapped_column(Integer, default=3)

    user: Mapped["User"] = relationship(back_populates="dashboard_layouts")
    card: Mapped["DashboardCard"] = relationship(back_populates="user_layouts")
