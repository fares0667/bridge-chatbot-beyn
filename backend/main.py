import uuid
from fastapi import FastAPI, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from backend.analytics.client import BridgeAnalyticsClient
from backend.memory.session import SessionMemoryStore
from backend.rag.config import settings
from backend.rag.generator import generate_answer
from backend.rag.store import QdrantRAGStore
from backend.router.intent import Intent, classify_intent
from backend.security.pii import sanitize_pii

app = FastAPI(title="Bridge Chatbot RAG API", version="0.3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_store: QdrantRAGStore | None = None
_memory = SessionMemoryStore(redis_url=settings.redis_url)
_analytics = BridgeAnalyticsClient()


def get_store() -> QdrantRAGStore:
    global _store
    if _store is None:
        _store = QdrantRAGStore()
    return _store


class AskRequest(BaseModel):
    query: str
    tenant_id: str = "BRIDGE"
    session_id: str | None = None
    top_k: int = 4


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "memory_backend": _memory.backend_name,
        "analytics_mode": "live" if settings.bridge_api_base_url else "mock",
    }


@app.post("/rag/ask")
def ask_rag(
    req: AskRequest,
    authorization: str | None = Header(default=None),
) -> dict:
    session_id = req.session_id or str(uuid.uuid4())
    clean_query, pii_masked = sanitize_pii(req.query)
    intent = classify_intent(clean_query)

    user_jwt: str | None = None
    if authorization and authorization.lower().startswith("bearer "):
        user_jwt = authorization.split(" ", 1)[1].strip()

    # 1. Action d'écriture refusée (Figma W03)
    if intent == Intent.ACTION_REFUSED_WRITE:
        answer = (
            "Je ne peux pas effectuer d'opérations bancaires depuis la messagerie. "
            "Pour votre sécurité, les virements, paiements et modifications se font uniquement "
            "depuis les sections dédiées de l'application."
        )
        _memory.append_turn(session_id, "user", clean_query)
        _memory.append_turn(session_id, "assistant", answer)
        return {
            "session_id": session_id,
            "query": clean_query,
            "intent": intent.value,
            "pii_masked": pii_masked,
            "tenant_id": req.tenant_id,
            "memory_backend": _memory.backend_name,
            "answer": answer,
            "data_card": None,
            "action_cta": {"label": "Aller aux virements", "route": "/transfers"},
            "ollama_ready": True,
            "sources": [],
        }

    # 2. Consultation Analytics en lecture seule via API REST / JWT (Figma W02)
    if intent in {
        Intent.ANALYTICS_BALANCE,
        Intent.ANALYTICS_MONTHLY_SPEND,
        Intent.ANALYTICS_CATEGORIES,
    }:
        data = _analytics.fetch(intent, user_jwt=user_jwt)
        if data.get("status") == "lookup_failed":
            answer = (
                "Je n'arrive pas à récupérer vos informations pour le moment. "
                "Veuillez réessayer dans quelques instants ou consulter votre espace compte."
            )
            data_card = None
        else:
            answer = data["message"]
            data_card = data["card"]

        _memory.append_turn(session_id, "user", clean_query)
        _memory.append_turn(session_id, "assistant", answer)
        return {
            "session_id": session_id,
            "query": clean_query,
            "intent": intent.value,
            "pii_masked": pii_masked,
            "tenant_id": req.tenant_id,
            "memory_backend": _memory.backend_name,
            "answer": answer,
            "data_card": data_card,
            "action_cta": {"label": "Parler à un conseiller", "route": "/advisor"},
            "ollama_ready": True,
            "sources": [],
        }

    # 3. Question service client → RAG Qdrant + Gemma 3 4B (Figma W01)
    history = _memory.get_history(session_id)
    store = get_store()
    contexts = store.search(clean_query, tenant_id=req.tenant_id, top_k=req.top_k)
    gen = generate_answer(clean_query, contexts, history=history)

    _memory.append_turn(session_id, "user", clean_query)
    _memory.append_turn(session_id, "assistant", gen["answer"])

    return {
        "session_id": session_id,
        "query": clean_query,
        "intent": intent.value,
        "pii_masked": pii_masked,
        "tenant_id": req.tenant_id,
        "memory_backend": _memory.backend_name,
        "answer": gen["answer"],
        "data_card": None,
        "action_cta": None,
        "ollama_ready": gen["ollama_ready"],
        "sources": contexts,
    }


@app.delete("/rag/session/{session_id}")
def reset_session(session_id: str) -> dict:
    _memory.clear(session_id)
    return {"status": "cleared", "session_id": session_id}
