import uuid
from typing import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_token
from app.db.session import get_db
from app.models import Role, User, UserRole

bearer_scheme = HTTPBearer(auto_error=False)


class CurrentUser:
    def __init__(self, user: User, roles: list[str]):
        self.user = user
        self.id = user.id
        self.institution_id = user.institution_id
        self.email = user.email
        self.full_name = user.full_name
        self.roles = roles


async def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> CurrentUser:
    if not creds:
        raise UnauthorizedError("Missing bearer token")
    try:
        payload = decode_token(creds.credentials)
    except Exception:
        raise UnauthorizedError("Invalid or expired token")

    if payload.get("type") != "access":
        raise UnauthorizedError("Invalid token type")

    user_id = uuid.UUID(payload["sub"])
    stmt = (
        select(User)
        .options(selectinload(User.roles).selectinload(UserRole.role))
        .where(User.id == user_id, User.is_active.is_(True))
    )
    user = (await db.execute(stmt)).scalar_one_or_none()
    if not user:
        raise UnauthorizedError("User not found or inactive")

    roles = [ur.role.name for ur in user.roles if ur.role]
    return CurrentUser(user=user, roles=roles)


def require_roles(*allowed_roles: str) -> Callable:
    async def _guard(current: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if not any(r in current.roles for r in allowed_roles):
            raise ForbiddenError(f"Requires one of roles: {', '.join(allowed_roles)}")
        return current

    return _guard
