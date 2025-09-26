from fastapi import Depends
from passlib.context import CryptContext  # type: ignore

from src.services.auth_service import AuthService
from src.services.category_service import CategoryService
from src.services.post_service import PostService
from src.services.user_service import UserService
from src.uow import AbstractUnitOfWork, get_uow


def get_auth_service() -> AuthService:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    return AuthService(pwd_context)


def get_post_service(uow: AbstractUnitOfWork = Depends(get_uow)) -> PostService:
    return PostService(uow)


def get_user_service(
    uow: AbstractUnitOfWork = Depends(get_uow),
    auth_service: AuthService = Depends(get_auth_service),
) -> UserService:
    return UserService(uow, auth_service)


def get_category_service(uow: AbstractUnitOfWork = Depends(get_uow)) -> CategoryService:
    return CategoryService(uow)
