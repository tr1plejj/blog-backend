from sqlalchemy import select, insert, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import RefreshToken


class RefreshTokenRepository:
    def __init__(self, session: AsyncSession):
        """
        Repository for handling database operations with RefreshToken models.

        :param session: AsyncSession to work with database.
        """
        self.session = session

    async def get_token_by_user_id(self, user_id: int) -> str | None:
        """
        Get user's refresh token.

        :param user_id: Unique user id.
        :return: Refresh token or None.
        """
        query = select(RefreshToken.refresh_token).filter_by(user_id=user_id)
        token = await self.session.execute(query)
        return token.scalar()

    async def write_token_for_user(self, user_id: int, refresh_token: str) -> None:
        """
        Write token for user in database.

        :param user_id: Unique user id.
        :param refresh_token: Token to write.
        :return: None.
        """
        stmt = insert(RefreshToken).values(user_id=user_id, refresh_token=refresh_token)
        await self.session.execute(stmt)

    async def check_if_user_exists(self, user_id: int) -> bool:
        """
        Check if record with provided user id exists.

        :param user_id: Unique user id.
        :return: True or False.
        """
        query = select(RefreshToken.id).filter_by(user_id=user_id)
        result = await self.session.execute(query)
        return bool(result.scalar())

    async def update_token_for_user(self, user_id: int, refresh_token: str) -> None:
        """
        Update refresh token for existing user.

        :param user_id: Unique user id.
        :param refresh_token: New refresh token for updating.
        :return: None.
        """
        stmt = (
            update(RefreshToken)
            .filter_by(user_id=user_id)
            .values(refresh_token=refresh_token)
        )
        await self.session.execute(stmt)
