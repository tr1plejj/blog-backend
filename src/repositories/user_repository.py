from sqlalchemy import select, update
from sqlalchemy.dialects.mysql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        """
        Repository for handling database operations with User models.

        :param session: AsyncSession to work with database.
        """
        self.session = session

    async def get_by_id(self, user_id: int) -> User:
        """
        Get user by id.

        :param user_id: Unique user id.
        :return: User model.
        """
        query = select(User).filter_by(id=user_id)
        user = await self.session.execute(query)
        return user.scalar()  # type: ignore

    async def create_user(self, email: str, hashed_password: str) -> None:
        """
        Create new user.

        :param email: User's email.
        :param hashed_password: User's hashed password.
        :return: None.
        """
        stmt = insert(User).values(email=email, hashed_password=hashed_password)
        await self.session.execute(stmt)

    async def check_if_email_in_db(self, email: str) -> bool:
        """
        Check, if user with provided email exists.

        :param email: User's email.
        :return: True or False.
        """
        query = select(User.email).filter_by(email=email)
        return bool(await self.session.scalar(query))

    async def get_by_email(self, email: str) -> User | None:
        """
        Get user by email.

        :param email: User's email.
        :return: User model or None.
        """
        query = select(User).filter_by(email=email)
        user = await self.session.execute(query)
        return user.scalar()

    async def check_if_user_is_admin(self, user_id: int) -> bool:
        """
        Check, if user is admin.

        :param user_id: Unique user id.
        :return: True or False.
        """
        query = select(User.is_admin).filter_by(id=user_id)
        is_admin = await self.session.execute(query)
        return is_admin.scalar()  # type: ignore

    async def change_user_role(self, user_id: int, admin_flag: bool) -> None:
        """
        Change user role from admin to user or from user to admin.

        :param user_id: Unique user id.
        :param admin_flag: Flag, make user admin or not.
        :return: None.
        """
        stmt = update(User).filter_by(id=user_id).values(is_admin=admin_flag)
        await self.session.execute(stmt)
