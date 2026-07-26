import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.notification import Notification
from app.repositories.notification_repository import NotificationRepository


class NotificationService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.notifications = NotificationRepository(session)

    async def notify(self, *, user_id: uuid.UUID, type: str, payload: dict) -> Notification:
        notification = await self.notifications.create(user_id=user_id, type=type, payload=payload)
        await self.session.commit()
        await self.session.refresh(notification)
        return notification

    async def list_for_user(self, user_id: uuid.UUID, *, unread_only: bool = False) -> list[Notification]:
        return await self.notifications.list_for_user(user_id, unread_only=unread_only)

    async def mark_read(self, notification_id: uuid.UUID) -> Notification:
        from datetime import datetime, timezone

        notification = await self.notifications.get_by_id(notification_id)
        if notification is None:
            raise NotFoundError("Notification not found.")
        notification.read_at = datetime.now(timezone.utc)
        await self.session.commit()
        await self.session.refresh(notification)
        return notification
