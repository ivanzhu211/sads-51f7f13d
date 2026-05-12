from __future__ import annotations

from collections.abc import Iterable

import yaml
from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.models import ApiProject, BackgroundTask, SchemaDefinition


def import_spec(session: Session, project: ApiProject, upload: UploadFile, raw_bytes: bytes) -> tuple[int, str]:
    detected_format = detect_format(upload.filename or "", raw_bytes)
    payload = load_payload(raw_bytes, detected_format)
    endpoint_defs = extract_endpoint_defs(payload)
    imported = 0
    for endpoint in endpoint_defs[:1000]:
        schema = SchemaDefinition(
            project_id=project.id,
            kind="endpoint",
            name=endpoint["name"],
            path=endpoint["path"],
            description=endpoint.get("description", ""),
            fields=endpoint,
            tags=endpoint.get("tags", []),
        )
        session.add(schema)
        imported += 1

    task = BackgroundTask(
        task_type="import",
        status="completed",
        payload={"project_id": project.id, "file_name": upload.filename or "upload"},
        result={"imported": imported, "format": detected_format},
    )
    session.add(task)
    session.commit()
    return imported, detected_format


def detect_format(filename: str, raw_bytes: bytes) -> str:
    if filename.endswith((".yaml", ".yml")):
        return "yaml"
    if filename.endswith(".json"):
        return "json"
    body = raw_bytes.lstrip()
    if body.startswith(b"{") or body.startswith(b"["):
        return "json"
    return "yaml"


def load_payload(raw_bytes: bytes, detected_format: str) -> dict:
    text = raw_bytes.decode("utf-8")
    if detected_format == "json":
        import json

        return json.loads(text)
    return yaml.safe_load(text) or {}


def extract_endpoint_defs(payload: dict) -> list[dict]:
    if "paths" in payload:
        endpoint_defs: list[dict] = []
        for path, methods in payload["paths"].items():
            for method, spec in (methods or {}).items():
                endpoint_defs.append(
                    {
                        "name": spec.get("summary") or f"{method.upper()} {path}",
                        "path": path,
                        "method": method.upper(),
                        "description": spec.get("description", ""),
                        "tags": spec.get("tags", []),
                    }
                )
        return endpoint_defs

    if "types" in payload:
        return [
            {
                "name": item.get("name", "Type"),
                "path": item.get("path", ""),
                "method": "TYPE",
                "description": item.get("description", ""),
                "tags": item.get("tags", []),
            }
            for item in payload.get("types", [])
        ]

    return [
        {
            "name": payload.get("title", "Imported spec"),
            "path": payload.get("path", "/"),
            "method": "GET",
            "description": payload.get("description", ""),
            "tags": payload.get("tags", []),
        }
    ]


def preview_fields(payload: dict, fields: Iterable[str]) -> dict:
    return {field: payload.get(field) for field in fields if field in payload}

