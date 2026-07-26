from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, ConflictError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.users = UserRepository(session)

    async def register(self, data: UserCreate) -> User:
        existing = await self.users.get_by_email(data.email)
        if existing is not None:
            raise ConflictError("An account with this email already exists.")

        user = await self.users.create(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
        )
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def authenticate(self, email: str, password: str) -> User:
        user = await self.users.get_by_email(email)
        if user is None or user.hashed_password is None:
            raise AuthenticationError("Invalid email or password.")
        if not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password.")
        if not user.is_active:
            raise AuthenticationError("This account has been deactivated.")
        return user

    async def login(self, email: str, password: str) -> str:
        user = await self.authenticate(email, password)
        return create_access_token(subject=str(user.id))

    async def get_or_create_google_user(
        self, *, google_id: str, email: str, full_name: str | None
    ) -> User:
        user = await self.users.get_by_google_id(google_id)
        if user is not None:
            return user

        # Same email registered via password first — link the Google identity
        # to the existing account instead of creating a duplicate.
        user = await self.users.get_by_email(email)
        if user is not None:
            user.google_id = google_id
            await self.session.commit()
            await self.session.refresh(user)
            return user

        user = await self.users.create(email=email, google_id=google_id, full_name=full_name)
        await self.session.commit()
        await self.session.refresh(user)
        return user
