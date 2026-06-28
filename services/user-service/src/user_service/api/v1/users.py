from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_async_session
from user_service.core.exceptions import NotFoundError
from user_service.schemas.user import UserCreate, UserRead, UserUpdate
from user_service.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/", response_model=list[UserRead])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
):
    service = UserService(session)
    return await service.list_users(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserRead)
async def get_user(
    user_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    service = UserService(session)
    user = await service.get_user(user_id)
    if not user:
        raise NotFoundError("User")
    return user


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(
    data: UserCreate,
    session: AsyncSession = Depends(get_async_session),
):
    service = UserService(session)
    return await service.create_user(data)


@router.patch("/{user_id}", response_model=UserRead)
async def update_user(
    user_id: int,
    data: UserUpdate,
    session: AsyncSession = Depends(get_async_session),
):
    service = UserService(session)
    user = await service.update_user(user_id, data)
    if not user:
        raise NotFoundError("User")
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    service = UserService(session)
    deleted = await service.delete_user(user_id)
    if not deleted:
        raise NotFoundError("User")
