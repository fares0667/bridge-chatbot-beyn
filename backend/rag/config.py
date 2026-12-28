import json
import logging
import os
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings

logger = logging.getLogger(__name__)


class RAGSettings(BaseSettings):
    # Qdrant: portable local embedded path by default; set QDRANT_URL for Docker/server mode
    qdrant_path: str = "./data/qdrant"
    qdrant_url: str | None = None
    qdrant_api_key: str | None = None
    collection_name: str = "bridge_kb"

    # Provider-agnostic embeddings (huggingface | openai_compatible | ollama | hash)
    # Default: DZiriBERT (alger-ia/dziribert) for Algerian Darija / Arabizi / Arabic / French
    embedding_provider: str = "huggingface"
    embedding_model: str = "alger-ia/dziribert"
    embedding_base_url: str | None = None
    embedding_api_key: str | None = None
    embedding_dimension: int | None = None
    embedding_max_length: int = 256
    embedding_local_files_only: bool = False

    # Hybrid retrieval (dense + sparse BM25-like hashed keyword vectors)
    chunk_size: int = 600
    chunk_overlap: int = 100
    score_threshold: float = 0.20
    sparse_vocab_size: int = 32768
    enable_hybrid_search: bool = True

    # Hybrid intent router (deterministic guardrails + semantic layer)
    enable_dziribert_router: bool = True
    intent_similarity_threshold: float = 0.58

    # Provider-agnostic LLM (ollama | openai_compatible | none)
    # Works with Ollama, vLLM, LM Studio, LiteLLM, OpenAI, Mistral, Groq, or no-LLM extractive mode
    llm_provider: str = "ollama"
    llm_model: str | None = None
    llm_base_url: str | None = None
    llm_api_key: str | None = None
    llm_temperature: float = 0.2
    llm_max_tokens: int = 512

    # Legacy Ollama aliases (kept for backwards compatibility when LLM_* are unset)
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "gemma3:4b"
    ollama_timeout_seconds: float = 120.0

    # Optional per-tenant model overrides JSON file (e.g. backend/tenants.example.json)
    tenant_profiles_path: str | None = None

    # Session memory (optional Redis; falls back gracefully to in-memory)
    redis_url: str | None = None
    session_max_messages: int = 12
    session_ttl_seconds: int = 1800

    # Multi-tenant allowlist (white-label isolation)
    allowed_tenants: list[str] = Field(
        default_factory=lambda: ["BRIDGE", "BNA", "BEA", "BDL", "WIMPY"]
    )

    # Read-only Bridge Analytics REST API
    bridge_api_base_url: str | None = None
    bridge_internal_api_key: str | None = None
    allow_mock_analytics: bool = True

    # Security / abuse protection
    rate_limit_per_minute: int = 30
    session_delete_token: str | None = None

    # CORS origins for Angular frontend
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:4200", "http://127.0.0.1:4200"]
    )

    model_config = {"env_file": ".env", "extra": "ignore"}

    def load_tenant_profiles(self) -> dict[str, dict]:
        if not self.tenant_profiles_path:
            return {}
        path = Path(self.tenant_profiles_path)
        if not path.exists():
            logger.warning("TENANT_PROFILES_PATH introuvable : %s", path)
            return {}
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            return {str(k).upper(): v for k, v in raw.items() if isinstance(v, dict)}
        except Exception as exc:
            logger.warning("Erreur lecture TENANT_PROFILES_PATH (%s) : %s", path, exc)
            return {}

    def get_llm_config(self, tenant_id: str | None = None):
        from backend.rag.llm.providers import LLMConfig

        provider = self.llm_provider
        model = self.llm_model or self.ollama_model
        base_url = self.llm_base_url or self.ollama_url
        api_key = self.llm_api_key
        temperature = self.llm_temperature
        max_tokens = self.llm_max_tokens
        timeout = self.ollama_timeout_seconds

        if tenant_id:
            override = self.load_tenant_profiles().get(tenant_id.upper())
            if override:
                provider = override.get("llm_provider", provider)
                model = override.get("llm_model", model)
                base_url = override.get("llm_base_url", base_url)
                if "llm_api_key_env" in override:
                    api_key = os.getenv(str(override["llm_api_key_env"]))
                elif "llm_api_key" in override:
                    api_key = override["llm_api_key"]
                temperature = float(override.get("llm_temperature", temperature))
                max_tokens = int(override.get("llm_max_tokens", max_tokens))
                timeout = float(override.get("llm_timeout_seconds", timeout))

        return LLMConfig(
            provider=provider,
            model=model,
            base_url=base_url,
            api_key=api_key,
            timeout_seconds=timeout,
            temperature=temperature,
            max_tokens=max_tokens,
        )


settings = RAGSettings()
