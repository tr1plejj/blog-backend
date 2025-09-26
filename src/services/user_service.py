from src.exceptions import (
    EmailHasAlreadyTaken,
    WrongCredentials,
    InvalidRefreshToken,
    OperationForYourself,
)
from src.schemas.payload_schemas import PayloadSchema
from src.schemas.user_schemas import UserAuthSchema
from src.services.auth_service import AuthService
from src.uow import AbstractUnitOfWork


class UserService:
    def __init__(self, uow: AbstractUnitOfWork, auth_service: AuthService):
        self.uow = uow
        self.auth_service = auth_service

    async def register_user(self, user: UserAuthSchema) -> None:
        if await self.uow.user_repository.check_if_email_in_db(str(user.email)):
            raise EmailHasAlreadyTaken
        hashed_password = self.auth_service.hash_password(user.password)
        await self.uow.user_repository.create_user(str(user.email), hashed_password)
        await self.uow.commit()

    async def login_user(self, user_credentials: UserAuthSchema) -> tuple[str, str]:
        user = await self.uow.user_repository.get_by_email(str(user_credentials.email))
        if not user:
            raise WrongCredentials
        if not self.auth_service.authenticate_user(
            user_credentials.password, user.hashed_password
        ):
            raise WrongCredentials
        user_is_admin = await self.uow.user_repository.check_if_user_is_admin(user.id)
        access_token, refresh_token = self.auth_service.encode_jwt_tokens(
            user.id, user.email, "admin" if user_is_admin else "user"
        )
        if not await self.uow.refresh_token_repository.check_if_user_exists(user.id):
            await self.uow.refresh_token_repository.write_token_for_user(
                user.id, refresh_token
            )
        else:
            await self.uow.refresh_token_repository.update_token_for_user(
                user.id, refresh_token
            )
        await self.uow.commit()
        return access_token, refresh_token

    async def refresh_user_access_token(self, refresh_token: str) -> str:
        decoded_refresh_token = self.auth_service.decode_refresh_token(refresh_token)
        user_id = decoded_refresh_token["user_id"]
        refresh_token_in_db = (
            await self.uow.refresh_token_repository.get_token_by_user_id(user_id)
        )
        if refresh_token_in_db != refresh_token:
            raise InvalidRefreshToken
        user = await self.uow.user_repository.get_by_id(user_id)
        new_access_token = self.auth_service.encode_access_token(
            user_id, user.email, "admin" if user.is_admin else "user"
        )
        return new_access_token

    async def change_user_role(
        self, payload: PayloadSchema, user_id: int, admin_flag: bool
    ) -> None:
        if payload.user_id == user_id:
            raise OperationForYourself
        await self.uow.user_repository.change_user_role(user_id, admin_flag)
        await self.uow.commit()
