from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import ApiProject, GeneratedArtifact
from app.schemas import ArtifactRead, GenerationRequest, GenerationResponse
from app.services.generation import generate_artifacts

router = APIRouter(prefix="/projects/{project_id}/artifacts", tags=["artifacts"])


@router.get("", response_model=list[ArtifactRead])
def list_artifacts(
    project_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ArtifactRead]:
    artifacts = db.query(GeneratedArtifact).filter(GeneratedArtifact.project_id == project_id).all()
    return [ArtifactRead.model_validate(item) for item in artifacts]


@router.post("/generate", response_model=GenerationResponse, status_code=status.HTTP_201_CREATED)
def generate_project_artifacts(
    project_id: int,
    payload: GenerationRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GenerationResponse:
    project = db.get(ApiProject, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    created = generate_artifacts(db, project, payload.formats)
    return GenerationResponse(created=[ArtifactRead.model_validate(item) for item in created])

