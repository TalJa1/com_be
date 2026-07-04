from pydantic import EmailStr

from app.schemas.base import CamelModel
from app.schemas.order import OrderOut


class LoginRequest(CamelModel):
    name: str
    email: EmailStr


class UserOut(CamelModel):
    name: str
    email: str
    avatar: str | None = None
    orders: list[OrderOut] = []


class TokenResponse(CamelModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ContributionOut(CamelModel):
    total: int
