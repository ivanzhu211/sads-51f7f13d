from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import BackgroundTask


def list_tasks(session: Session, limit: int = 20) -> list[BackgroundTask]:
    return session.scalars(select(BackgroundTask).order_by(BackgroundTask.created_at.desc()).limit(limit)).all()


def create_task(session: Session, task_type: str, payload: dict) -> BackgroundTask:
    task = BackgroundTask(task_type=task_type, status="queued", payload=payload, result={})
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def complete_task(session: Session, task: BackgroundTask, result: dict) -> BackgroundTask:
    task.status = "completed"
    task.result = result
    session.add(task)
    session.commit()
    session.refresh(task)
    return task

