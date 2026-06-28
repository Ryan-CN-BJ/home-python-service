import re

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from user_service.core.exceptions import DuplicateError
from user_service.models.user import User
from user_service.schemas.user import UserCreate, UserUpdate
from user_service.services.password import hash_password


class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        stmt = select(User).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_user(self, user_id: int) -> User | None:
        return await self.session.get(User, user_id)

    async def create_user(self, data: UserCreate) -> User:
        user = User(
            email=data.email,
            username=data.username,
            hashed_password=hash_password(data.password),
            is_active=data.is_active,
        )
        self.session.add(user)
        try:
            await self.session.commit()
        except IntegrityError as e:
            await self.session.rollback()
            match = re.search(r"Key \((.+?)\)=", str(e.orig))
            raise DuplicateError(field=match.group(1) if match else "value")
        await self.session.refresh(user)
        return user

    async def update_user(self, user_id: int, data: UserUpdate) -> User | None:
        user = await self.session.get(User, user_id)
        if not user:
            return None
        update_data = data.model_dump(exclude_unset=True)
        if "password" in update_data:
            update_data["hashed_password"] = hash_password(update_data.pop("password"))
        for key, value in update_data.items():
            setattr(user, key, value)
        try:
            await self.session.commit()
        except IntegrityError as e:
            await self.session.rollback()
            match = re.search(r"Key \((.+?)\)=", str(e.orig))
            raise DuplicateError(field=match.group(1) if match else "value")
        await self.session.refresh(user)
        return user

    async def delete_user(self, user_id: int) -> bool:
        user = await self.session.get(User, user_id)
        if not user:
            return False
        await self.session.delete(user)
        await self.session.commit()
        return True
