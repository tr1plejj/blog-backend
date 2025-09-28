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
        """
        Service for handling user-related operations such as registration,
        authentication, token refresh and role changes.

        :param uow: Unit of Work instance managing repositories and transactions.
        :param auth_service: AuthService instance for password hashing and JWT handling.
        """
        self.uow = uow
        self.auth_service = auth_service

    async def register_user(self, user: UserAuthSchema) -> None:
        """
        Register a new user.

        Hashes the provided password and writes a new user record to the database.
        Raises an error if the email is already registered.

        :param user: Schema with user credentials (email and password).
        :return: None
        :raises EmailHasAlreadyTaken: If the email is already present in the database.
        """
        if await self.uow.user_repository.check_if_email_in_db(str(user.email)):
            raise EmailHasAlreadyTaken
        hashed_password = self.auth_service.hash_password(user.password)
        await self.uow.user_repository.create_user(str(user.email), hashed_password)
        await self.uow.commit()

    async def login_user(self, user_credentials: UserAuthSchema) -> tuple[str, str]:
        """
        Authenticate a user and return JWT tokens.

        Validates credentials, determines user role, issues access and refresh tokens,
        and stores/updates the refresh token in the repository.

        :param user_credentials: Schema with user credentials (email and password).
        :return: Tuple of (access_token, refresh_token).
        :raises WrongCredentials: If the email is not found or password is incorrect.
        """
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
        """
        Refresh access token using a valid refresh token.

        Decodes and validates the provided refresh token, checks it against the stored
        token for the user, and returns a newly issued short-lived access token.

        :param refresh_token: The refresh JWT token.
        :return: Newly issued access token (string).
        :raises InvalidRefreshToken: If the provided token doesn't match the stored one.
        """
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
        """
        Change a user's role (grant or revoke admin privileges).

        Prevents a user from changing their own role.

        :param payload: Payload schema containing the actor's user_id.
        :param user_id: ID of the user whose role will be changed.
        :param admin_flag: New admin flag value (True to grant admin, False to revoke).
        :return: None
        :raises OperationForYourself: If the actor attempts to change their own role.
        """
        if payload.user_id == user_id:
            raise OperationForYourself
        await self.uow.user_repository.change_user_role(user_id, admin_flag)
        await self.uow.commit()
