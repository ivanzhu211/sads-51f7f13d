from __future__ import annotations

from collections.abc import Generator

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.db.session import get_session_maker
from app.models import User
from app.services.auth import get_user_by_session_token


def get_db() -> Generator[Session, None, None]:
    session = get_session_maker()()
    try:
        yield session
    finally:
        session.close()


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    headers = request.headers if request is not None else {}
    token = headers.get("X-Session-Token")
    if token is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing session token")
    user = get_user_by_session_token(db, token)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session")
    return user
