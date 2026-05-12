from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.session import get_engine
from app.models import ApiProject, SystemSetting, User, Workspace, WorkspaceMember
from app.services.auth import hash_password


def initialize_database() -> None:
    Base.metadata.create_all(bind=get_engine())


def seed_database(session: Session) -> None:
    if session.scalar(select(User).where(User.username == "admin")) is None:
        admin = User(username="admin", password_hash=hash_password("admin123"))
        session.add(admin)
        session.flush()

        workspace = Workspace(
            slug="core-platform",
            name="Core Platform",
            description="Seed workspace for SpecLab.",
            owner_id=admin.id,
        )
        session.add(workspace)
        session.flush()

        session.add(WorkspaceMember(workspace_id=workspace.id, user_id=admin.id, role="owner"))
        project = ApiProject(
            workspace_id=workspace.id,
            name="Billing API",
            summary="Seed API project for documentation and schema examples.",
            api_style="rest",
            tags=["billing", "payments"],
        )
        session.add(project)
        session.flush()
        session.add(
            SystemSetting(
                key="default_workspace_slug",
                value=workspace.slug,
            )
        )
        session.commit()

