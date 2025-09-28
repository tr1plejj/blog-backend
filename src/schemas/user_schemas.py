from pydantic import EmailStr

from src.schemas.base import BaseSanitizeModel


class UserSchema(BaseSanitizeModel):
    user_id: int
    email: EmailStr
    type: str

    class Config:
        from_attributes = True


class UserAuthSchema(BaseSanitizeModel):
    email: EmailStr
    password: str
