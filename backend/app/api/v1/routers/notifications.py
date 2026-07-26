import uuid

from fastapi import APIRouter

from app.api.v1.deps import CurrentUser, DbSession
from app.schemas.notification import NotificationRead
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=list[NotificationRead])
async def list_notifications(
    db: DbSession, current_user: CurrentUser, unread_only: bool = False
) -> list[NotificationRead]:
    service = NotificationService(db)
    return await service.list_for_user(current_user.id, unread_only=unread_only)


@router.post("/{notification_id}/read", response_model=NotificationRead)
async def mark_notification_read(
    notification_id: uuid.UUID, db: DbSession, current_user: CurrentUser
) -> NotificationRead:
    service = NotificationService(db)
    return await service.mark_read(notification_id)
