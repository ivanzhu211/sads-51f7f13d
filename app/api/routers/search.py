from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import Workspace
from app.schemas import SearchResult
from app.services.search import search_workspace

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=list[SearchResult])
def search(
    workspace_id: int,
    q: str,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SearchResult]:
    return search_workspace(db, workspace_id, q)

