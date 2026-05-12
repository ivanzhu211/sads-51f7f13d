from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import ApiProject, GeneratedArtifact, SchemaDefinition


def generate_artifacts(session: Session, project: ApiProject, formats: list[str]) -> list[GeneratedArtifact]:
    settings = get_settings()
    project_dir = settings.data_dir / "artifacts" / f"workspace-{project.workspace_id}" / f"project-{project.id}"
    project_dir.mkdir(parents=True, exist_ok=True)

    created: list[GeneratedArtifact] = []
    openapi_doc = build_openapi_document(session, project)
    graphql_doc = build_graphql_document(session, project)
    html_doc = build_html_document(project, openapi_doc)
    mock_doc = build_mock_config(project, openapi_doc)
    payloads = {
        "openapi_yaml": yaml.safe_dump(openapi_doc, sort_keys=False),
        "openapi_json": json.dumps(openapi_doc, indent=2),
        "graphql_sdl": graphql_doc,
        "html": html_doc,
        "mock_config": json.dumps(mock_doc, indent=2),
    }

    for format_name in formats:
        content = payloads.get(format_name)
        if content is None:
            continue
        suffix = {
            "openapi_yaml": "openapi.yaml",
            "openapi_json": "openapi.json",
            "graphql_sdl": "schema.graphql",
            "html": "docs.html",
            "mock_config": "mock.json",
        }[format_name]
        target = project_dir / suffix
        target.write_text(content, encoding="utf-8")
        artifact = GeneratedArtifact(
            project_id=project.id,
            format=format_name,
            file_path=str(target),
            checksum=hashlib.sha256(content.encode("utf-8")).hexdigest(),
        )
        session.add(artifact)
        created.append(artifact)

    session.commit()
    for artifact in created:
        session.refresh(artifact)
    return created


def build_openapi_document(session: Session, project: ApiProject) -> dict:
    schemas = session.query(SchemaDefinition).filter(SchemaDefinition.project_id == project.id).all()
    paths: dict[str, dict] = {}
    for schema in schemas:
        if not schema.path:
            continue
        paths.setdefault(schema.path, {})
        paths[schema.path]["get"] = {
            "summary": schema.name,
            "description": schema.description,
            "responses": {"200": {"description": "OK"}},
        }
    return {
        "openapi": "3.0.3",
        "info": {"title": project.name, "version": "0.1.0"},
        "paths": paths,
    }


def build_graphql_document(session: Session, project: ApiProject) -> str:
    schemas = session.query(SchemaDefinition).filter(SchemaDefinition.project_id == project.id, SchemaDefinition.kind == "graphql").all()
    lines = [f"type Query {{", "  ping: String", "}"]
    for schema in schemas:
        fields = schema.fields.get("properties", {})
        lines.append(f"type {schema.name} {{")
        for field_name, field_config in fields.items():
            field_type = field_config.get("type", "String")
            lines.append(f"  {field_name}: {field_type}")
        lines.append("}")
    return "\n".join(lines)


def build_html_document(project: ApiProject, openapi_doc: dict) -> str:
    path_count = len(openapi_doc.get("paths", {}))
    return f"""<!doctype html>
<html>
  <head>
    <meta charset="utf-8">
    <title>{project.name} docs</title>
  </head>
  <body>
    <h1>{project.name}</h1>
    <p>{project.summary}</p>
    <p>Documented paths: {path_count}</p>
  </body>
</html>
"""


def build_mock_config(project: ApiProject, openapi_doc: dict) -> dict:
    return {
        "project": project.name,
        "base_path": "/mock",
        "routes": list(openapi_doc.get("paths", {}).keys()),
    }

