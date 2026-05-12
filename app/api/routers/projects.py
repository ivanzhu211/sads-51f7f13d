from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import ApiProject, User, VersionSnapshot
from app.schemas import ProjectRead, SnapshotCreate, SnapshotRead

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> ProjectRead:
    project = db.get(ApiProject, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectRead.model_validate(project)


@router.post("/{project_id}/snapshots", response_model=SnapshotRead, status_code=status.HTTP_201_CREATED)
def create_snapshot(
    project_id: int,
    payload: SnapshotCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SnapshotRead:
    project = db.get(ApiProject, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    snapshot = VersionSnapshot(
        project_id=project.id,
        version=payload.version,
        diff_summary=payload.diff_summary,
        snapshot=payload.snapshot,
    )
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    return SnapshotRead.model_validate(snapshot)

