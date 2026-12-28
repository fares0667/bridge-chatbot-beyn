import json
import logging
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, StreamingResponse

from backend.analytics.client import BridgeAnalyticsClient
from backend.memory.session import SessionMemoryStore
from backend.rag.config import settings
from backend.rag.generator import generate_answer, stream_answer
from backend.rag.store import QdrantRAGStore
from backend.router.intent import Intent, classify_intent_with_source
from backend.schemas import (
    ActionCta,
    AskRequest,
    AskResponse,
    DataCard,
    HealthResponse,
    SessionResetResponse,
    SourceItem,
)
from backend.security.pii import sanitize_pii
from backend.security.rate_limit import SlidingWindowRateLimiter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

_store: QdrantRAGStore | None = None
_http_client: httpx.AsyncClient | None = None
_memory = SessionMemoryStore(
    redis_url=settings.redis_url,
    max_turns=settings.session_max_messages,
    ttl_seconds=settings.session_ttl_seconds,
)
_analytics = BridgeAnalyticsClient()
_limiter = SlidingWindowRateLimiter(max_requests=settings.rate_limit_per_minute, window_seconds=60)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    global _http_client
    _http_client = httpx.AsyncClient(timeout=settings.ollama_timeout_seconds)
    yield
    if _http_client is not None:
        await _http_client.aclose()
        _http_client = None


app = FastAPI(
    title="Bridge Chatbot RAG API",
    version="0.4.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_store() -> QdrantRAGStore:
    global _store
    if _store is None:
        _store = QdrantRAGStore()
    return _store


def _validate_tenant(tenant_id: str) -> str:
    normalized = tenant_id.strip().upper()
    allowed = {t.upper() for t in settings.allowed_tenants}
    if normalized not in allowed:
        raise HTTPException(
            status_code=403,
            detail=f"Tenant non autorisé : {normalized}",
        )
    return normalized


def _extract_bearer(authorization: str | None) -> str | None:
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
        return token or None
    return None


def _check_rate_limit(request: Request, tenant_id: str) -> None:
    client_host = request.client.host if request.client else "unknown"
    allowed, retry_after = _limiter.allow(f"{tenant_id}:{client_host}")
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=f"Trop de requêtes. Réessayez dans {retry_after}s.",
            headers={"Retry-After": str(retry_after)},
        )


def _build_response(
    *,
    session_id: str,
    clean_query: str,
    intent: Intent,
    intent_source: str,
    pii_masked: bool,
    pii_types: list[str],
    tenant_id: str,
    answer: str,
    data_card: dict | None = None,
    action_cta: dict | None = None,
    llm_ready: bool = True,
    llm_provider: str | None = None,
    llm_model: str | None = None,
    sources: list[dict] | None = None,
) -> AskResponse:
    cfg = settings.get_llm_config(tenant_id)
    return AskResponse(
        session_id=session_id,
        query=clean_query,
        intent=intent.value,
        intent_source=intent_source,
        pii_masked=pii_masked,
        pii_types=pii_types,
        tenant_id=tenant_id,
        memory_backend=_memory.backend_name,
        analytics_mode=_analytics.mode,
        answer=answer,
        data_card=DataCard(**data_card) if data_card else None,
        action_cta=ActionCta(**action_cta) if action_cta else None,
        llm_provider=llm_provider or cfg.provider,
        llm_model=llm_model or cfg.model,
        llm_ready=llm_ready,
        ollama_ready=llm_ready,
        sources=[SourceItem(**s) for s in (sources or [])],
    )


def _persist_turn(session_id: str, tenant_id: str, user_msg: str, assistant_msg: str) -> None:
    _memory.append_turn(session_id, "user", user_msg, tenant_id=tenant_id)
    _memory.append_turn(session_id, "assistant", assistant_msg, tenant_id=tenant_id)


def _deterministic_reply(intent: Intent) -> tuple[str, dict | None] | None:
    if intent == Intent.GREETING:
        return (
            "Bonjour ! Je suis l'assistant Bridge. Posez-moi vos questions sur vos services, "
            "les cartes CIB/Edahabia, WimPay, les horaires ou vos dépenses (en français, arabe ou darija/arabizi).",
            None,
        )
    if intent == Intent.ACTION_REFUSED_WRITE:
        return (
            "Je ne peux pas effectuer d'opérations bancaires depuis la messagerie. "
            "Pour votre sécurité, les virements, paiements et modifications se font uniquement "
            "depuis les sections dédiées de l'application.",
            {"label": "Aller aux virements", "route": "/transfers"},
        )
    if intent == Intent.ESCALATION_HUMAN:
        return (
            "Je peux vous mettre en relation avec un conseiller Bridge. "
            "Consultez l'onglet Historique ou votre espace Compte pour suivre votre demande — "
            "aucune donnée bancaire sensible ne sera transmise sans votre validation.",
            {"label": "Voir mes comptes & support", "route": "/accounts"},
        )
    return None


async def _handle_analytics(
    intent: Intent,
    user_jwt: str | None,
) -> tuple[str, dict | None, dict]:
    data = await _analytics.fetch(intent, user_jwt=user_jwt, client=_http_client)
    status = data.get("status")
    if status == "auth_required":
        return (
            "Pour consulter vos informations personnelles en lecture seule, veuillez vous authentifier "
            "dans l'application Bridge.",
            None,
            {"label": "Ouvrir Comptes & Cartes", "route": "/accounts"},
        )
    if status == "lookup_failed":
        return (
            "Je n'arrive pas à récupérer vos informations pour le moment. "
            "Veuillez réessayer dans quelques instants ou consulter votre espace compte.",
            None,
            {"label": "Ouvrir Comptes & Cartes", "route": "/accounts"},
        )
    return data["message"], data.get("card"), {"label": "Ouvrir Comptes & Cartes", "route": "/accounts"}


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    llm_cfg = settings.get_llm_config()
    profiles = sorted(settings.load_tenant_profiles().keys())
    return HealthResponse(
        status="ok",
        memory_backend=_memory.backend_name,
        analytics_mode=_analytics.mode,
        llm_provider=llm_cfg.provider,
        llm_model=llm_cfg.model,
        embedding_provider=settings.embedding_provider,
        embedding_model=settings.embedding_model,
        hybrid_search=settings.enable_hybrid_search,
        allowed_tenants=settings.allowed_tenants,
        tenant_profiles_loaded=profiles,
    )


@app.post("/rag/ask", response_model=AskResponse)
async def ask_rag(
    req: AskRequest,
    request: Request,
    authorization: str | None = Header(default=None),
) -> AskResponse:
    tenant_id = _validate_tenant(req.tenant_id)
    _check_rate_limit(request, tenant_id)

    session_id = req.session_id or str(uuid.uuid4())
    clean_query, pii_masked, pii_types = sanitize_pii(req.query.strip())
    intent, intent_source = classify_intent_with_source(clean_query)
    user_jwt = _extract_bearer(authorization)

    logger.info(
        "ask tenant=%s intent=%s source=%s pii=%s",
        tenant_id,
        intent.value,
        intent_source,
        pii_masked,
    )

    # 1. Réponses déterministes (salutation, refus écriture, escalade humain)
    det = _deterministic_reply(intent)
    if det is not None:
        answer, cta = det
        _persist_turn(session_id, tenant_id, clean_query, answer)
        return _build_response(
            session_id=session_id,
            clean_query=clean_query,
            intent=intent,
            intent_source=intent_source,
            pii_masked=pii_masked,
            pii_types=pii_types,
            tenant_id=tenant_id,
            answer=answer,
            action_cta=cta,
        )

    # 2. Consultation Analytics en lecture seule via API REST / JWT
    if intent in {
        Intent.ANALYTICS_BALANCE,
        Intent.ANALYTICS_MONTHLY_SPEND,
        Intent.ANALYTICS_CATEGORIES,
    }:
        answer, data_card, cta = await _handle_analytics(intent, user_jwt)
        _persist_turn(session_id, tenant_id, clean_query, answer)
        return _build_response(
            session_id=session_id,
            clean_query=clean_query,
            intent=intent,
            intent_source=intent_source,
            pii_masked=pii_masked,
            pii_types=pii_types,
            tenant_id=tenant_id,
            answer=answer,
            data_card=data_card,
            action_cta=cta,
        )

    # 3. Question service client → RAG hybride Qdrant + LLM configurable par tenant
    history = _memory.get_history(session_id, tenant_id=tenant_id)
    store = get_store()
    contexts = store.search(clean_query, tenant_id=tenant_id, top_k=req.top_k)
    gen = await generate_answer(
        clean_query, contexts, history=history, client=_http_client, tenant_id=tenant_id
    )
    _persist_turn(session_id, tenant_id, clean_query, gen["answer"])

    return _build_response(
        session_id=session_id,
        clean_query=clean_query,
        intent=intent,
        intent_source=intent_source,
        pii_masked=pii_masked,
        pii_types=pii_types,
        tenant_id=tenant_id,
        answer=gen["answer"],
        llm_ready=gen.get("llm_ready", gen.get("ollama_ready", True)),
        llm_provider=gen.get("provider"),
        llm_model=gen.get("model"),
        sources=contexts,
    )


@app.post("/rag/ask/stream")
async def ask_rag_stream(
    req: AskRequest,
    request: Request,
    authorization: str | None = Header(default=None),
) -> StreamingResponse:
    tenant_id = _validate_tenant(req.tenant_id)
    _check_rate_limit(request, tenant_id)

    session_id = req.session_id or str(uuid.uuid4())
    clean_query, pii_masked, pii_types = sanitize_pii(req.query.strip())
    intent, intent_source = classify_intent_with_source(clean_query)
    user_jwt = _extract_bearer(authorization)
    llm_cfg = settings.get_llm_config(tenant_id)

    def sse(event: str, payload: dict) -> str:
        return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"

    async def event_generator() -> AsyncIterator[str]:
        base_meta = {
            "session_id": session_id,
            "query": clean_query,
            "intent": intent.value,
            "intent_source": intent_source,
            "pii_masked": pii_masked,
            "pii_types": pii_types,
            "tenant_id": tenant_id,
            "memory_backend": _memory.backend_name,
            "analytics_mode": _analytics.mode,
            "llm_provider": llm_cfg.provider,
            "llm_model": llm_cfg.model,
        }

        det = _deterministic_reply(intent)
        if det is not None:
            answer, cta = det
            _persist_turn(session_id, tenant_id, clean_query, answer)
            yield sse("meta", {**base_meta, "data_card": None, "action_cta": cta, "sources": []})
            yield sse("token", {"token": answer})
            yield sse("done", {"llm_ready": True, "ollama_ready": True})
            return

        if intent in {
            Intent.ANALYTICS_BALANCE,
            Intent.ANALYTICS_MONTHLY_SPEND,
            Intent.ANALYTICS_CATEGORIES,
        }:
            answer, data_card, cta = await _handle_analytics(intent, user_jwt)
            _persist_turn(session_id, tenant_id, clean_query, answer)
            yield sse("meta", {**base_meta, "data_card": data_card, "action_cta": cta, "sources": []})
            yield sse("token", {"token": answer})
            yield sse("done", {"llm_ready": True, "ollama_ready": True})
            return

        history = _memory.get_history(session_id, tenant_id=tenant_id)
        store = get_store()
        contexts = store.search(clean_query, tenant_id=tenant_id, top_k=req.top_k)
        yield sse("meta", {**base_meta, "data_card": None, "action_cta": None, "sources": contexts})

        full_answer_parts: list[str] = []
        llm_ready = True
        async for evt in stream_answer(
            clean_query, contexts, history=history, client=_http_client, tenant_id=tenant_id
        ):
            token = evt.get("token", "")
            llm_ready = bool(evt.get("llm_ready", evt.get("ollama_ready", True)))
            if token:
                full_answer_parts.append(token)
                yield sse("token", {"token": token})

        _persist_turn(session_id, tenant_id, clean_query, "".join(full_answer_parts).strip())
        yield sse("done", {"llm_ready": llm_ready, "ollama_ready": llm_ready})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.delete("/rag/session/{session_id}", response_model=SessionResetResponse)
def reset_session(
    session_id: str,
    tenant_id: str = Query(default="BRIDGE"),
    x_session_token: str | None = Header(default=None),
) -> SessionResetResponse:
    if settings.session_delete_token and x_session_token != settings.session_delete_token:
        raise HTTPException(status_code=401, detail="Jeton de suppression de session invalide.")
    normalized_tenant = _validate_tenant(tenant_id)
    _memory.clear(session_id, tenant_id=normalized_tenant)
    return SessionResetResponse(status="cleared", session_id=session_id)
