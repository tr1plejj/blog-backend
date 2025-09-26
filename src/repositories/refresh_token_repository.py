from sqlalchemy import select, insert, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.models import RefreshToken


class RefreshTokenRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_token_by_user_id(self, user_id: int) -> str | None:
        query = select(RefreshToken.refresh_token).filter_by(user_id=user_id)
        token = await self.session.execute(query)
        return token.scalar()

    async def write_token_for_user(self, user_id: int, refresh_token: str) -> None:
        stmt = insert(RefreshToken).values(user_id=user_id, refresh_token=refresh_token)
        await self.session.execute(stmt)

    async def check_if_user_exists(self, user_id: int) -> bool:
        query = select(RefreshToken.id).filter_by(user_id=user_id)
        return bool(await self.session.execute(query))

    async def update_token_for_user(self, user_id: int, refresh_token: str) -> None:
        stmt = (
            update(RefreshToken)
            .filter_by(user_id=user_id)
            .values(refresh_token=refresh_token)
        )
        await self.session.execute(stmt)
