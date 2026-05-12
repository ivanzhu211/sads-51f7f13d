from __future__ import annotations

from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe

from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import AuthSession, User


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)


def authenticate_user(session: Session, username: str, password: str) -> User | None:
    user = session.scalar(select(User).where(User.username == username))
    if user is None or not user.is_active:
        return None

    now = datetime.now(timezone.utc)
    locked_until = _as_utc(user.locked_until)
    if locked_until and locked_until > now:
        return None

    if not verify_password(password, user.password_hash):
        _record_failed_login(user, now)
        session.add(user)
        session.commit()
        return None

    user.failed_login_count = 0
    user.failed_login_started_at = None
    user.locked_until = None
    session.add(user)
    session.commit()
    return user


def _record_failed_login(user: User, now: datetime) -> None:
    window = timedelta(minutes=10)
    lockout = timedelta(minutes=15)
    if user.failed_login_started_at is None or now - user.failed_login_started_at > window:
        user.failed_login_started_at = now
        user.failed_login_count = 1
    else:
        user.failed_login_count += 1

    if user.failed_login_count >= 5:
        user.locked_until = now + lockout


def create_session(session: Session, user: User) -> AuthSession:
    token = token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=12)
    auth_session = AuthSession(token=token, user_id=user.id, expires_at=expires_at)
    session.add(auth_session)
    session.commit()
    session.refresh(auth_session)
    return auth_session


def get_user_by_session_token(session: Session, token: str | None) -> User | None:
    if not token:
        return None
    auth_session = session.scalar(select(AuthSession).where(AuthSession.token == token))
    if auth_session is None:
        return None
    now = datetime.now(timezone.utc)
    expires_at = _as_utc(auth_session.expires_at)
    if expires_at <= now:
        session.delete(auth_session)
        session.commit()
        return None
    return session.get(User, auth_session.user_id)


def default_admin_credentials() -> tuple[str, str]:
    settings = get_settings()
    return ("admin", "admin123")


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
