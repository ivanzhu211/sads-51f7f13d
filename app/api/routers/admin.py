from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import ApiProject, SystemSetting
from app.schemas import ImportResult, LintReport, LintRequest, SystemSettingRead, TaskRead
from app.services.import_export import import_spec, preview_fields
from app.services.lint import lint_schema
from app.services.tasks import create_task, list_tasks

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/tasks", response_model=list[TaskRead])
def tasks(current_user=Depends(get_current_user), db: Session = Depends(get_db)) -> list[TaskRead]:
    return [TaskRead.model_validate(task) for task in list_tasks(db)]


@router.post("/tasks", response_model=TaskRead)
def queue_task(task_type: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)) -> TaskRead:
    task = create_task(db, task_type, {"source": "manual"})
    return TaskRead.model_validate(task)


@router.post("/lint", response_model=LintReport)
def lint(payload: LintRequest, current_user=Depends(get_current_user)) -> LintReport:
    return lint_schema(payload)


@router.post("/import", response_model=ImportResult)
async def import_project_spec(
    project_id: int,
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ImportResult:
    project = db.get(ApiProject, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    imported, detected_format = import_spec(db, project, file, await file.read())
    return ImportResult(imported=imported, file_name=file.filename or "upload", detected_format=detected_format)


@router.get("/settings", response_model=list[SystemSettingRead])
def settings(current_user=Depends(get_current_user), db: Session = Depends(get_db)) -> list[SystemSettingRead]:
    return [SystemSettingRead.model_validate(item) for item in db.query(SystemSetting).all()]

