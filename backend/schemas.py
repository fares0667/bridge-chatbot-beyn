from typing import Literal

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000, description="Question client")
    tenant_id: str = Field(default="BRIDGE", min_length=2, max_length=32)
    session_id: str | None = Field(default=None, max_length=128)
    top_k: int = Field(default=4, ge=1, le=10)


class BreakdownItem(BaseModel):
    name: str
    amount: str
    percent: float


class DataCard(BaseModel):
    type: Literal["balance", "monthly_spend", "categories"]
    label: str
    value: str
    subtitle: str
    breakdown: list[BreakdownItem] | None = None


class ActionCta(BaseModel):
    label: str
    route: str


class SourceItem(BaseModel):
    score: float
    text: str
    source: str
    title: str = ""
    category: str = ""
    retrieval: str = "hybrid"


class AskResponse(BaseModel):
    session_id: str
    query: str
    intent: str
    intent_source: str = "rules"
    pii_masked: bool
    pii_types: list[str] = Field(default_factory=list)
    tenant_id: str
    memory_backend: str
    analytics_mode: str = "mock"
    answer: str
    data_card: DataCard | None = None
    action_cta: ActionCta | None = None
    llm_provider: str = "ollama"
    llm_model: str = "gemma3:4b"
    llm_ready: bool = True
    ollama_ready: bool = True
    sources: list[SourceItem] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str
    memory_backend: str
    analytics_mode: str
    llm_provider: str
    llm_model: str
    embedding_provider: str
    embedding_model: str
    hybrid_search: bool
    allowed_tenants: list[str]
    tenant_profiles_loaded: list[str] = Field(default_factory=list)


class SessionResetResponse(BaseModel):
    status: str
    session_id: str
