from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select

from app.api.routers import (
    admin_router,
    artifacts_router,
    auth_router,
    projects_router,
    recommendations_router,
    schemas_router,
    search_router,
    workspaces_router,
)
from app.api.deps import get_db
from app.core.bootstrap import initialize_database, seed_database
from app.core.config import get_settings
from app.models import ApiProject, Workspace


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    initialize_database()
    db_gen = get_db()
    db = next(db_gen)
    try:
        seed_database(db)
    finally:
        db.close()
        db_gen.close()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.include_router(auth_router, prefix="/api")
    app.include_router(workspaces_router, prefix="/api")
    app.include_router(projects_router, prefix="/api")
    app.include_router(schemas_router, prefix="/api")
    app.include_router(artifacts_router, prefix="/api")
    app.include_router(search_router, prefix="/api")
    app.include_router(recommendations_router, prefix="/api")
    app.include_router(admin_router, prefix="/api")

    @app.get("/", response_class=HTMLResponse)
    def home(db=Depends(get_db)):
        workspace_count = db.scalar(select(func.count()).select_from(Workspace)) or 0
        project_count = db.scalar(select(func.count()).select_from(ApiProject)) or 0
        return f"""
        <html>
          <head><title>SpecLab</title></head>
          <body>
            <h1>SpecLab</h1>
            <p>Workspaces: {workspace_count}</p>
            <p>Projects: {project_count}</p>
            <p>Open <a href="/docs">API docs</a>.</p>
          </body>
        </html>
        """

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()
