from __future__ import annotations

from cachetools import TTLCache
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import ApiProject, SchemaDefinition
from app.schemas import SearchResult


cache = TTLCache(maxsize=256, ttl=get_settings().cache_ttl_seconds)


def recommend_projects(session: Session, project_id: int, limit: int = 5) -> list[SearchResult]:
    cache_key = ("project", project_id, limit)
    if cache_key in cache:
        return cache[cache_key]

    project = session.get(ApiProject, project_id)
    if project is None:
        return []

    candidates = session.scalars(
        select(ApiProject).where(ApiProject.workspace_id == project.workspace_id, ApiProject.id != project.id)
    ).all()
    project_tags = set(project.tags or [])
    ranked: list[tuple[int, ApiProject]] = []
    for candidate in candidates:
        overlap = len(project_tags.intersection(candidate.tags or []))
        name_bonus = 1 if candidate.name.split()[0].lower() == project.name.split()[0].lower() else 0
        ranked.append((overlap * 2 + name_bonus, candidate))

    ranked.sort(key=lambda item: item[0], reverse=True)
    if not ranked:
        ranked = [(0, candidate) for candidate in candidates]

    suggestions: list[SearchResult] = []
    for score, candidate in ranked[:limit]:
        suggestions.append(
            SearchResult(
                entity_type="project",
                entity_id=candidate.id,
                title=candidate.name,
                summary=candidate.summary,
                score=float(score),
            )
        )

    if not suggestions:
        for schema in session.scalars(select(SchemaDefinition).where(SchemaDefinition.project_id == project.id)).all():
            suggestions.append(
                SearchResult(
                    entity_type="schema",
                    entity_id=schema.id,
                    title=schema.name,
                    summary=schema.description or schema.path,
                    score=0.5,
                )
            )

    cache[cache_key] = suggestions[:limit]
    return cache[cache_key]

