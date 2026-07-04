from app.schemas.base import CamelModel
from app.schemas.order import OrderOut


class GoogleLoginRequest(CamelModel):
    # The ID token (JWT) returned by Google Identity Services on the frontend.
    credential: str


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
