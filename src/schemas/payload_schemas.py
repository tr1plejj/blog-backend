from pydantic import EmailStr

from src.schemas.base import BaseSanitizeModel


class PayloadSchema(BaseSanitizeModel):
    user_id: int
    email: EmailStr
    type: str
