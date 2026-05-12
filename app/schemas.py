from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(APIModel):
    access_token: str
    token_type: str = "session"


class LoginRequest(APIModel):
    username: str = Field(min_length=3)
    password: str = Field(min_length=1)


class UserRead(APIModel):
    id: int
    username: str
    is_active: bool
    created_at: datetime


class WorkspaceCreate(APIModel):
    slug: str = Field(min_length=3, max_length=80)
    name: str = Field(min_length=1, max_length=120)
    description: str = ""


class WorkspaceRead(APIModel):
    id: int
    slug: str
    name: str
    description: str
    owner_id: int
    created_at: datetime


class WorkspaceMemberRead(APIModel):
    id: int
    workspace_id: int
    user_id: int
    role: str
    created_at: datetime


class ProjectCreate(APIModel):
    name: str = Field(min_length=1, max_length=160)
    summary: str = ""
    api_style: str = Field(default="rest", max_length=24)
    tags: list[str] = Field(default_factory=list)


class ProjectRead(APIModel):
    id: int
    workspace_id: int
    name: str
    summary: str
    api_style: str
    tags: list[str]
    created_at: datetime


class SchemaCreate(APIModel):
    kind: str = Field(default="endpoint", max_length=32)
    name: str = Field(min_length=1, max_length=160)
    path: str = ""
    description: str = ""
    fields: dict = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)


class SchemaRead(APIModel):
    id: int
    project_id: int
    kind: str
    name: str
    path: str
    description: str
    fields: dict
    tags: list[str]
    created_at: datetime
    updated_at: datetime


class SnapshotCreate(APIModel):
    version: str = Field(min_length=1, max_length=32)
    diff_summary: str = ""
    snapshot: dict = Field(default_factory=dict)


class SnapshotRead(APIModel):
    id: int
    project_id: int
    version: str
    diff_summary: str
    snapshot: dict
    created_at: datetime


class ArtifactRead(APIModel):
    id: int
    project_id: int
    format: str
    file_path: str
    checksum: str
    created_at: datetime


class GenerationRequest(APIModel):
    formats: list[str] = Field(default_factory=lambda: ["openapi_yaml", "openapi_json", "graphql_sdl", "html"])


class GenerationResponse(APIModel):
    created: list[ArtifactRead]


class SearchResult(APIModel):
    entity_type: str
    entity_id: int
    title: str
    summary: str
    score: float = 0.0


class RecommendationResponse(APIModel):
    project_id: int
    recommendations: list[SearchResult]


class LintRequest(APIModel):
    name: str
    description: str = ""
    fields: dict = Field(default_factory=dict)
    kind: str = "endpoint"


class LintIssue(APIModel):
    severity: str
    code: str
    message: str


class LintReport(APIModel):
    issues: list[LintIssue]


class TaskRead(APIModel):
    id: int
    task_type: str
    status: str
    payload: dict
    result: dict
    created_at: datetime
    updated_at: datetime


class ImportResult(APIModel):
    imported: int
    file_name: str
    detected_format: str


class SystemSettingRead(APIModel):
    key: str
    value: str

