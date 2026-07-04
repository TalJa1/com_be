from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUserDep, SessionDep
from app.core.security import create_access_token
from app.models import Order, User
from app.schemas.user import LoginRequest, TokenResponse, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


async def _load_user_with_orders(session: SessionDep, user_id: int) -> User:
    stmt = (
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.orders).selectinload(Order.items))
    )
    return (await session.scalars(stmt)).one()


@router.post("/login", response_model=TokenResponse, response_model_exclude_none=True)
async def login(payload: LoginRequest, session: SessionDep) -> TokenResponse:
    """Email-based login: creates the user on first sight.

    Deliberately password-less for now; a Google OAuth flow can later land on
    the same user row (matched by email, `provider` switched to "google").
    """
    email = payload.email.lower()
    user = await session.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(name=payload.name, email=email, provider="email")
        session.add(user)
    else:
        user.name = payload.name
    await session.commit()

    user = await _load_user_with_orders(session, user.id)
    return TokenResponse(access_token=create_access_token(user.id), user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut, response_model_exclude_none=True)
async def me(current_user: CurrentUserDep, session: SessionDep) -> UserOut:
    user = await _load_user_with_orders(session, current_user.id)
    return UserOut.model_validate(user)
