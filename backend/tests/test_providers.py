import json
import math
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from backend import main
from backend.rag.config import settings
from backend.rag.embedder import HashEmbedder, build_embedder
from backend.rag.llm.providers import (
    ExtractiveOnlyProvider,
    LLMConfig,
    OllamaProvider,
    OpenAICompatibleProvider,
    build_llm_provider,
)
from backend.rag.store import DocumentChunk, QdrantRAGStore


def test_build_llm_provider_variants():
    assert isinstance(build_llm_provider(LLMConfig(provider="ollama")), OllamaProvider)
    assert isinstance(
        build_llm_provider(LLMConfig(provider="openai_compatible")),
        OpenAICompatibleProvider,
    )
    assert isinstance(build_llm_provider(LLMConfig(provider="vllm")), OpenAICompatibleProvider)
    assert isinstance(build_llm_provider(LLMConfig(provider="lmstudio")), OpenAICompatibleProvider)
    assert isinstance(build_llm_provider(LLMConfig(provider="none")), ExtractiveOnlyProvider)

    with pytest.raises(ValueError):
        build_llm_provider(LLMConfig(provider="unknown_vendor"))


@pytest.mark.asyncio
async def test_extractive_provider_returns_context():
    provider = ExtractiveOnlyProvider(LLMConfig(provider="none", model="extractive"))
    messages = [
        {
            "role": "user",
            "content": (
                "<contexte_documentaire>\n[1] (faq.jsonl) RIB à 20 chiffres.\n</contexte_documentaire>"
                "\n<question_client>Mon RIB ?</question_client>"
            ),
        }
    ]
    res = await provider.generate(messages)
    assert res["llm_ready"] is True
    assert res["provider"] == "none"
    assert "RIB à 20 chiffres." in res["answer"]


@pytest.mark.asyncio
async def test_openai_compatible_generate_and_stream():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers.get("authorization") == "Bearer test-key"
        body = json.loads(request.content.decode("utf-8"))
        if body.get("stream"):
            sse_data = (
                'data: {"choices":[{"delta":{"content":"Bon"}}]}\n\n'
                'data: {"choices":[{"delta":{"content":"jour"}}]}\n\n'
                "data: [DONE]\n\n"
            )
            return httpx.Response(200, text=sse_data, headers={"content-type": "text/event-stream"})
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "Réponse vLLM"}}]},
        )

    transport = httpx.MockTransport(handler)
    cfg = LLMConfig(
        provider="openai_compatible",
        model="llama-3.1-70b",
        base_url="http://vllm.local/v1",
        api_key="test-key",
    )
    provider = OpenAICompatibleProvider(cfg)
    async with httpx.AsyncClient(transport=transport) as client:
        res = await provider.generate([{"role": "user", "content": "Salut"}], client=client)
        assert res["answer"] == "Réponse vLLM"
        assert res["llm_ready"] is True
        assert res["provider"] == "openai_compatible"

        tokens = []
        async for evt in provider.stream([{"role": "user", "content": "Salut"}], client=client):
            if evt["token"]:
                tokens.append(evt["token"])
        assert "".join(tokens) == "Bonjour"


def test_hash_embedder_and_dimension_mismatch_guard(tmp_path: Path, monkeypatch):
    emb = build_embedder(provider="hash", dimension=128)
    assert isinstance(emb, HashEmbedder)
    vecs = emb.encode(["Comment obtenir mon RIB ?", "Kifech njib RIB"])
    assert len(vecs) == 2
    assert len(vecs[0]) == 128
    norm = math.sqrt(sum(x * x for x in vecs[0]))
    assert abs(norm - 1.0) < 1e-5

    monkeypatch.setattr(settings, "qdrant_path", str(tmp_path / "qdrant_test"))
    monkeypatch.setattr(settings, "collection_name", "white_label_test")

    store1 = QdrantRAGStore(embedder=emb)
    count = store1.upsert_chunks(
        [DocumentChunk(text="RIB 20 chiffres", source="faq.jsonl", tenant_id="BRIDGE")]
    )
    assert count == 1
    store1.client.close()

    # Opening same collection with a different embedding dimension raises a clear ValueError
    emb_other = HashEmbedder(dimension=256)
    with pytest.raises(ValueError, match="Dimension mismatch"):
        QdrantRAGStore(embedder=emb_other)


def test_tenant_profile_overrides_and_health(tmp_path: Path, monkeypatch):
    profile_file = tmp_path / "tenants.json"
    profile_file.write_text(
        json.dumps(
            {
                "BNA": {
                    "llm_provider": "openai_compatible",
                    "llm_model": "llama-3.1-70b",
                    "llm_base_url": "http://vllm.bna.internal/v1",
                    "llm_api_key_env": "TEST_BNA_KEY",
                },
                "BDL": {
                    "llm_provider": "none",
                    "llm_model": "extractive",
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(settings, "tenant_profiles_path", str(profile_file))
    monkeypatch.setenv("TEST_BNA_KEY", "secret-bna-key")

    bna_cfg = settings.get_llm_config("BNA")
    assert bna_cfg.provider == "openai_compatible"
    assert bna_cfg.model == "llama-3.1-70b"
    assert bna_cfg.api_key == "secret-bna-key"

    bdl_cfg = settings.get_llm_config("BDL")
    assert bdl_cfg.provider == "none"

    client = TestClient(main.app)
    h = client.get("/health")
    assert h.status_code == 200
    body = h.json()
    assert "llm_provider" in body
    assert "embedding_provider" in body
    assert set(body["tenant_profiles_loaded"]) == {"BDL", "BNA"}
