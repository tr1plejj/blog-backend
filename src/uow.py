from abc import ABC, abstractmethod
from typing import Callable

from src.infrastructure.database.core import sessionmaker
from src.repositories.category_repository import CategoryRepository
from src.repositories.post_repository import PostRepository
from src.repositories.refresh_token_repository import RefreshTokenRepository
from src.repositories.user_repository import UserRepository


class AbstractUnitOfWork(ABC):
    user_repository: UserRepository
    refresh_token_repository: RefreshTokenRepository
    post_repository: PostRepository
    category_repository: CategoryRepository

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.rollback()

    @abstractmethod
    async def commit(self):
        raise NotImplementedError

    @abstractmethod
    async def rollback(self):
        raise NotImplementedError


class UnitOfWork(AbstractUnitOfWork):
    def __init__(self, session_factory: Callable):
        self.session_factory = session_factory

    async def __aenter__(self):
        self.session = self.session_factory()
        self.user_repository = UserRepository(self.session)
        self.refresh_token_repository = RefreshTokenRepository(self.session)
        self.post_repository = PostRepository(self.session)
        self.category_repository = CategoryRepository(self.session)
        return await super().__aenter__()

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await super().__aexit__(exc_type, exc_val, exc_tb)
        await self.session.close()

    async def commit(self):
        try:
            await self.session.commit()
        except Exception:
            await self.rollback()

    async def rollback(self):
        await self.session.rollback()


async def get_uow():
    uow = UnitOfWork(sessionmaker)
    async with uow:
        yield uow
