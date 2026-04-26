from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.career_logic import sync_user_trajectory
from app.core.security import create_access_token, hash_password, verify_password
from app.models import NotificationToken, User
from app.schemas.user import (
    GroupCheckResponse,
    NotificationTokenIn,
    TokenResponse,
    UserLogin,
    UserProfile,
    UserRegister,
    UserUpdate,
)
from app.services.etu import ETUClient

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.get("/check-group", response_model=GroupCheckResponse)
async def check_group(group: str = Query(..., min_length=1, max_length=64)):
    """Проверяет, существует ли группа в актуальном расписании ETU."""
    exists = await ETUClient().group_exists(group.strip())
    return GroupCheckResponse(group=group, exists=exists)


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(
    payload: UserRegister,
    background: BackgroundTasks,
    db: Session = Depends(get_db),
):
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="email already in use")
    if payload.etu_group:
        exists = await ETUClient().group_exists(payload.etu_group.strip())
        if exists is False:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Группа «{payload.etu_group}» не найдена в расписании ЛЭТИ",
            )
    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name,
        etu_group=payload.etu_group,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    background.add_task(_sync_trajectory_safely, user.id)

    return TokenResponse(access_token=create_access_token(str(user.id)))


@router.post("/login", response_model=TokenResponse)
async def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid credentials")
    return TokenResponse(access_token=create_access_token(str(user.id)))


@router.post("/token", response_model=TokenResponse, include_in_schema=False)
async def token_swagger(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """OAuth2-совместимый эндпоинт для Swagger UI (принимает form-data)."""
    user = db.scalar(select(User).where(User.email == form.username))
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid credentials")
    return TokenResponse(access_token=create_access_token(str(user.id)))


@router.get("/me", response_model=UserProfile)
async def me(current: User = Depends(get_current_user)):
    return current


@router.patch("/me", response_model=UserProfile)
async def update_me(
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    if payload.full_name is not None:
        current.full_name = payload.full_name
    if payload.etu_group is not None:
        new_group = payload.etu_group.strip()
        if new_group:
            exists = await ETUClient().group_exists(new_group)
            if exists is False:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Группа «{new_group}» не найдена в расписании ЛЭТИ",
                )
        current.etu_group = new_group or None
    if payload.home_address is not None:
        current.home_address = payload.home_address
        await _resolve_home_coords(current)
    if payload.leave_buffer_minutes is not None:
        current.leave_buffer_minutes = payload.leave_buffer_minutes
    db.commit()
    db.refresh(current)
    return current


@router.post("/notification-tokens", status_code=204)
async def register_token(
    payload: NotificationTokenIn,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    existing = db.scalar(
        select(NotificationToken)
        .where(NotificationToken.user_id == current.id)
        .where(NotificationToken.token == payload.token)
    )
    if existing:
        return
    db.add(NotificationToken(user_id=current.id, token=payload.token, platform=payload.platform))
    db.commit()


async def _resolve_home_coords(user: User) -> None:
    from app.services import petersburg_geo

                                                                            
    user.home_lat = None
    user.home_lon = None

    if not user.home_address:
        return

    point = await petersburg_geo.geocode(user.home_address)

    if point:
        user.home_lat = point.lat
        user.home_lon = point.lon


def _sync_trajectory_safely(user_id: int) -> None:
    import asyncio

    from app.database import SessionLocal

    async def _run():
        db = SessionLocal()
        try:
            user = db.get(User, user_id)
            if user:
                await sync_user_trajectory(db, user)
        finally:
            db.close()

    try:
        asyncio.run(_run())
    except RuntimeError:
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(_run())
        finally:
            loop.close()
