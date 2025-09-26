from pydantic import BaseModel, EmailStr


class PayloadSchema(BaseModel):
    user_id: int
    email: EmailStr
    type: str
