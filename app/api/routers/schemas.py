from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import ApiProject, SchemaDefinition
from app.schemas import LintReport, LintRequest, SchemaCreate, SchemaRead
from app.services.lint import lint_schema

router = APIRouter(prefix="/projects/{project_id}/schemas", tags=["schemas"])


@router.get("", response_model=list[SchemaRead])
def list_schemas(project_id: int, current_user=Depends(get_current_user), db: Session = Depends(get_db)) -> list[SchemaRead]:
    schemas = db.query(SchemaDefinition).filter(SchemaDefinition.project_id == project_id).all()
    return [SchemaRead.model_validate(item) for item in schemas]


@router.post("", response_model=SchemaRead, status_code=status.HTTP_201_CREATED)
def create_schema(
    project_id: int,
    payload: SchemaCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SchemaRead:
    project = db.get(ApiProject, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    schema = SchemaDefinition(
        project_id=project.id,
        kind=payload.kind,
        name=payload.name,
        path=payload.path,
        description=payload.description,
        fields=payload.fields,
        tags=payload.tags,
    )
    db.add(schema)
    db.commit()
    db.refresh(schema)
    return SchemaRead.model_validate(schema)


@router.post("/lint", response_model=LintReport)
def lint_project_schema(
    project_id: int,
    payload: LintRequest,
    current_user=Depends(get_current_user),
) -> LintReport:
    return lint_schema(payload)

