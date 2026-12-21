from pydantic_settings import BaseSettings


class RAGSettings(BaseSettings):
    # Qdrant: local embedded path on E: by default; set QDRANT_URL for Docker/server mode
    qdrant_path: str = "E:/BEYN_AI_Models/qdrant_data"
    qdrant_url: str | None = None
    qdrant_api_key: str | None = None
    collection_name: str = "bridge_kb"

    # Strong multilingual embeddings for French + Arabic / Darija
    embedding_model: str = "BAAI/bge-m3"

    # Chunking & retrieval
    chunk_size: int = 600
    chunk_overlap: int = 100
    score_threshold: float = 0.40

    # Local LLM via Ollama
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "gemma3:4b"

    # Session memory (optional Redis; falls back to in-memory if None/unreachable)
    redis_url: str | None = None

    # Read-only Bridge Analytics REST API (if empty, uses realistic mock data)
    bridge_api_base_url: str | None = None
    bridge_internal_api_key: str | None = None

    # CORS origins for Angular frontend
    cors_origins: list[str] = ["http://localhost:4200", "http://127.0.0.1:4200"]

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = RAGSettings()
