from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import ApiProject, SchemaDefinition, Workspace
from app.schemas import SearchResult


def search_workspace(session: Session, workspace_id: int, query: str, limit: int = 10) -> list[SearchResult]:
    normalized = f"%{query.strip()}%"
    results: list[SearchResult] = []

    projects = session.scalars(
        select(ApiProject).where(
            ApiProject.workspace_id == workspace_id,
            or_(ApiProject.name.ilike(normalized), ApiProject.summary.ilike(normalized)),
        )
    ).all()
    for project in projects:
        results.append(
            SearchResult(
                entity_type="project",
                entity_id=project.id,
                title=project.name,
                summary=project.summary,
                score=1.0,
            )
        )

    schemas = session.scalars(
        select(SchemaDefinition).join(ApiProject).where(
            ApiProject.workspace_id == workspace_id,
            or_(
                SchemaDefinition.name.ilike(normalized),
                SchemaDefinition.path.ilike(normalized),
                SchemaDefinition.description.ilike(normalized),
            ),
        )
    ).all()
    for schema in schemas:
        results.append(
            SearchResult(
                entity_type="schema",
                entity_id=schema.id,
                title=schema.name,
                summary=schema.description or schema.path,
                score=0.8,
            )
        )

    deduped: dict[tuple[str, int], SearchResult] = {}
    for item in results:
        deduped[(item.entity_type, item.entity_id)] = item
    return list(deduped.values())[:limit]


def list_workspace_projects(session: Session, workspace_id: int) -> list[ApiProject]:
    return session.scalars(select(ApiProject).where(ApiProject.workspace_id == workspace_id)).all()

