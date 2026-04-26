from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    full_name: Optional[str] = None
    etu_group: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserProfile(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    etu_group: Optional[str]
    speciality: Optional[str]
    home_address: Optional[str]
    home_lat: Optional[float]
    home_lon: Optional[float]
    leave_buffer_minutes: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    etu_group: Optional[str] = None
    home_address: Optional[str] = None
    leave_buffer_minutes: Optional[int] = Field(default=None, ge=0, le=120)


class NotificationTokenIn(BaseModel):
    token: str
    platform: str = "fcm"


class GroupCheckResponse(BaseModel):
    group: str
    exists: Optional[bool]                                                    
