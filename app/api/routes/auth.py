import httpx
from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUserDep, SessionDep
from app.core.config import get_settings
from app.core.security import create_access_token
from app.models import Order, User
from app.schemas.user import GoogleLoginRequest, TokenResponse, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])

GOOGLE_TOKENINFO_URL = "https://oauth2.googleapis.com/tokeninfo"


async def _verify_google_credential(credential: str) -> dict:
    """Verify a Google ID token and return its claims (name, email, picture...).

    Google's tokeninfo endpoint checks the signature and expiry for us;
    we additionally check the audience so tokens minted for other apps
    are rejected.
    """
    async with httpx.AsyncClient(timeout=10) as http:
        resp = await http.get(GOOGLE_TOKENINFO_URL, params={"id_token": credential})
    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Google token không hợp lệ hoặc đã hết hạn")
    claims = resp.json()

    settings = get_settings()
    if settings.google_client_id and claims.get("aud") != settings.google_client_id:
        raise HTTPException(status_code=401, detail="Google token không thuộc ứng dụng này")
    if claims.get("email_verified") not in ("true", True):
        raise HTTPException(status_code=401, detail="Email Google chưa được xác minh")
    return claims


async def _load_user_with_orders(session: SessionDep, user_id: int) -> User:
    stmt = (
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.orders).selectinload(Order.items))
    )
    return (await session.scalars(stmt)).one()


@router.post("/google", response_model=TokenResponse, response_model_exclude_none=True)
async def google_login(payload: GoogleLoginRequest, session: SessionDep) -> TokenResponse:
    """Sign in with Google: verify the ID token, upsert the user, issue our JWT.

    No local account or password — the user row is just a mirror of the
    Google profile (name, email, avatar), refreshed on every login.
    """
    claims = await _verify_google_credential(payload.credential)
    email = claims["email"].lower()
    name = claims.get("name") or email.split("@")[0]
    avatar = claims.get("picture")

    user = await session.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(name=name, email=email, avatar=avatar, provider="google")
        session.add(user)
    else:
        user.name = name
        user.avatar = avatar
        user.provider = "google"
    await session.commit()

    user = await _load_user_with_orders(session, user.id)
    return TokenResponse(access_token=create_access_token(user.id), user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut, response_model_exclude_none=True)
async def me(current_user: CurrentUserDep, session: SessionDep) -> UserOut:
    user = await _load_user_with_orders(session, current_user.id)
    return UserOut.model_validate(user)
