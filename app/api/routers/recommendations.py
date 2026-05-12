from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.schemas import RecommendationResponse
from app.services.recommendations import recommend_projects

router = APIRouter(prefix="/projects/{project_id}/recommendations", tags=["recommendations"])


@router.get("", response_model=RecommendationResponse)
def recommendations(
    project_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RecommendationResponse:
    return RecommendationResponse(project_id=project_id, recommendations=recommend_projects(db, project_id))

