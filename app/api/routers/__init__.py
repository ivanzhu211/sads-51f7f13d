from app.api.routers.admin import router as admin_router
from app.api.routers.artifacts import router as artifacts_router
from app.api.routers.auth import router as auth_router
from app.api.routers.projects import router as projects_router
from app.api.routers.recommendations import router as recommendations_router
from app.api.routers.schemas import router as schemas_router
from app.api.routers.search import router as search_router
from app.api.routers.workspaces import router as workspaces_router

__all__ = [
    "admin_router",
    "artifacts_router",
    "auth_router",
    "projects_router",
    "recommendations_router",
    "schemas_router",
    "search_router",
    "workspaces_router",
]

