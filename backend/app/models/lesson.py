from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Lesson(Base):
    __tablename__ = "lessons"
    __table_args__ = (UniqueConstraint("etu_group", "etu_lesson_id", name="uq_group_lesson"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    etu_group: Mapped[str] = mapped_column(String(64), index=True)
    etu_lesson_id: Mapped[str] = mapped_column(String(64), index=True)

    subject: Mapped[str] = mapped_column(String(255))
    kind: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    teacher: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    starts_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    ends_at: Mapped[datetime] = mapped_column(DateTime)

    building_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    room: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    is_cancelled: Mapped[bool] = mapped_column(default=False)
    fingerprint: Mapped[str] = mapped_column(String(64))

    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )


class ScheduleSnapshot(Base):
    __tablename__ = "schedule_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    etu_group: Mapped[str] = mapped_column(String(64), index=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    raw_hash: Mapped[str] = mapped_column(String(64))
