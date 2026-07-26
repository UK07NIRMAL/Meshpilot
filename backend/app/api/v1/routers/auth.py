from fastapi import APIRouter, status

from app.api.v1.deps import CurrentUser, DbSession
from app.core.security import create_access_token
from app.schemas.auth import GoogleAuthRequest, GoogleLoginURL, LoginRequest, Token
from app.schemas.user import UserCreate, UserRead
from app.services.auth_service import AuthService
from app.services.google_oauth import GoogleOAuthClient

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: DbSession) -> UserRead:
    service = AuthService(db)
    user = await service.register(payload)
    return user


@router.post("/login", response_model=Token)
async def login(payload: LoginRequest, db: DbSession) -> Token:
    service = AuthService(db)
    access_token = await service.login(payload.email, payload.password)
    return Token(access_token=access_token)


@router.get("/google/login", response_model=GoogleLoginURL)
async def google_login() -> GoogleLoginURL:
    """Returns the Google consent screen URL for the frontend to redirect the user to."""
    client = GoogleOAuthClient()
    return GoogleLoginURL(url=client.build_authorization_url())


@router.post("/google/callback", response_model=Token)
async def google_callback(payload: GoogleAuthRequest, db: DbSession) -> Token:
    """Exchanges the authorization code the frontend received from Google for a MeshPilot session token."""
    client = GoogleOAuthClient()
    userinfo = await client.exchange_code_for_userinfo(payload.code)

    service = AuthService(db)
    user = await service.get_or_create_google_user(
        google_id=userinfo["sub"],
        email=userinfo["email"],
        full_name=userinfo.get("name"),
    )
    access_token = create_access_token(subject=str(user.id))
    return Token(access_token=access_token)


@router.get("/me", response_model=UserRead)
async def me(current_user: CurrentUser) -> UserRead:
    return current_user
