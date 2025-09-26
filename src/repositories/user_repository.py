from sqlalchemy import select, update
from sqlalchemy.dialects.mysql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: int) -> User:
        query = select(User).filter_by(id=user_id)
        user = await self.session.execute(query)
        return user.scalar()  # type: ignore

    async def create_user(self, email: str, hashed_password: str) -> None:
        stmt = insert(User).values(email=email, hashed_password=hashed_password)
        await self.session.execute(stmt)

    async def check_if_email_in_db(self, email: str) -> bool:
        query = select(User.email).filter_by(email=email)
        return bool(await self.session.scalar(query))

    async def get_by_email(self, email: str) -> User | None:
        query = select(User).filter_by(email=email)
        user = await self.session.execute(query)
        return user.scalar()

    async def check_if_user_is_admin(self, user_id: int) -> bool:
        query = select(User.is_admin).filter_by(id=user_id)
        is_admin = await self.session.execute(query)
        return is_admin.scalar()  # type: ignore

    async def change_user_role(self, user_id: int, admin_flag: bool) -> None:
        stmt = update(User).filter_by(id=user_id).values(is_admin=admin_flag)
        await self.session.execute(stmt)
