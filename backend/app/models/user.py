from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Float, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    etu_group: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    etu_student_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    speciality: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    disciplines: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)

    home_address: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    home_lat: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    home_lon: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    leave_buffer_minutes: Mapped[int] = mapped_column(Integer, default=10)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    participations: Mapped[list["EventParticipation"]] = relationship(  # noqa: F821
        back_populates="user", cascade="all, delete-orphan"
    )
    notification_tokens: Mapped[list["NotificationToken"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class NotificationToken(Base):
    __tablename__ = "notification_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token: Mapped[str] = mapped_column(String(512))
    platform: Mapped[str] = mapped_column(String(16), default="fcm")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped[User] = relationship(back_populates="notification_tokens")
