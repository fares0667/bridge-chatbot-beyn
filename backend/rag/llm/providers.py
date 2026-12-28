import json
import logging
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Protocol

import httpx

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LLMConfig:
    provider: str = "ollama"  # ollama | openai_compatible | none
    model: str = "gemma3:4b"
    base_url: str = "http://localhost:11434"
    api_key: str | None = None
    timeout_seconds: float = 120.0
    temperature: float = 0.2
    max_tokens: int = 512


class LLMProvider(Protocol):
    config: LLMConfig

    async def generate(
        self,
        messages: list[dict],
        client: httpx.AsyncClient | None = None,
    ) -> dict: ...

    async def stream(
        self,
        messages: list[dict],
        client: httpx.AsyncClient | None = None,
    ) -> AsyncIterator[dict]: ...


def _unavailable_message(provider: str, detail: str) -> str:
    return (
        f"Le moteur LLM ({provider}) n'est pas disponible pour le moment ({detail}), "
        "mais la recherche hybride Qdrant a bien trouvé les extraits correspondants ci-dessous."
    )


class OllamaProvider:
    """Adaptateur pour Ollama local ou distant (/api/chat)."""

    def __init__(self, config: LLMConfig) -> None:
        self.config = config
        self._url = f"{config.base_url.rstrip('/')}/api/chat"

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key}"
        return headers

    async def generate(
        self,
        messages: list[dict],
        client: httpx.AsyncClient | None = None,
    ) -> dict:
        payload = {
            "model": self.config.model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": self.config.temperature},
        }
        try:
            if client is not None:
                resp = await client.post(
                    self._url,
                    json=payload,
                    headers=self._headers(),
                    timeout=self.config.timeout_seconds,
                )
            else:
                async with httpx.AsyncClient(timeout=self.config.timeout_seconds) as tmp:
                    resp = await tmp.post(self._url, json=payload, headers=self._headers())
            resp.raise_for_status()
            data = resp.json()
            return {
                "answer": data.get("message", {}).get("content", "").strip(),
                "model": self.config.model,
                "provider": "ollama",
                "llm_ready": True,
                "ollama_ready": True,
            }
        except httpx.ConnectError:
            return {
                "answer": _unavailable_message("ollama", f"{self.config.base_url} inaccessible"),
                "model": self.config.model,
                "provider": "ollama",
                "llm_ready": False,
                "ollama_ready": False,
            }
        except httpx.TimeoutException:
            return {
                "answer": "Le modèle local met trop de temps à répondre. Réessayez dans quelques instants.",
                "model": self.config.model,
                "provider": "ollama",
                "llm_ready": False,
                "ollama_ready": False,
            }
        except Exception as exc:
            logger.warning("Ollama generation failed: %s", exc)
            return {
                "answer": "Une erreur est survenue lors de la génération de la réponse locale.",
                "model": self.config.model,
                "provider": "ollama",
                "llm_ready": False,
                "ollama_ready": False,
            }

    async def stream(
        self,
        messages: list[dict],
        client: httpx.AsyncClient | None = None,
    ) -> AsyncIterator[dict]:
        payload = {
            "model": self.config.model,
            "messages": messages,
            "stream": True,
            "options": {"temperature": self.config.temperature},
        }

        async def _run(active: httpx.AsyncClient) -> AsyncIterator[dict]:
            async with active.stream(
                "POST",
                self._url,
                json=payload,
                headers=self._headers(),
                timeout=self.config.timeout_seconds,
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    chunk = json.loads(line)
                    token = chunk.get("message", {}).get("content", "")
                    if token:
                        yield {"token": token, "done": False, "llm_ready": True, "ollama_ready": True}
                    if chunk.get("done"):
                        yield {"token": "", "done": True, "llm_ready": True, "ollama_ready": True}
                        return

        try:
            if client is not None:
                async for evt in _run(client):
                    yield evt
            else:
                async with httpx.AsyncClient(timeout=self.config.timeout_seconds) as tmp:
                    async for evt in _run(tmp):
                        yield evt
        except httpx.ConnectError:
            yield {
                "token": _unavailable_message("ollama", f"{self.config.base_url} inaccessible"),
                "done": True,
                "llm_ready": False,
                "ollama_ready": False,
            }
        except Exception as exc:
            logger.warning("Ollama streaming failed: %s", exc)
            yield {
                "token": "Une erreur est survenue lors de la génération de la réponse locale.",
                "done": True,
                "llm_ready": False,
                "ollama_ready": False,
            }


class OpenAICompatibleProvider:
    """Adaptateur universel /v1/chat/completions : OpenAI, vLLM, LM Studio, LiteLLM, Mistral, Groq, Azure/passerelle banque."""

    def __init__(self, config: LLMConfig) -> None:
        self.config = config
        base = config.base_url.rstrip("/")
        if base.endswith("/chat/completions"):
            self._url = base
        elif base.endswith("/v1"):
            self._url = f"{base}/chat/completions"
        else:
            self._url = f"{base}/v1/chat/completions"

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key}"
        return headers

    async def generate(
        self,
        messages: list[dict],
        client: httpx.AsyncClient | None = None,
    ) -> dict:
        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            "stream": False,
        }
        try:
            if client is not None:
                resp = await client.post(
                    self._url,
                    json=payload,
                    headers=self._headers(),
                    timeout=self.config.timeout_seconds,
                )
            else:
                async with httpx.AsyncClient(timeout=self.config.timeout_seconds) as tmp:
                    resp = await tmp.post(self._url, json=payload, headers=self._headers())
            resp.raise_for_status()
            data = resp.json()
            choices = data.get("choices") or []
            content = choices[0].get("message", {}).get("content", "") if choices else ""
            return {
                "answer": str(content).strip(),
                "model": self.config.model,
                "provider": "openai_compatible",
                "llm_ready": True,
                "ollama_ready": True,
            }
        except httpx.ConnectError:
            return {
                "answer": _unavailable_message("openai_compatible", f"{self.config.base_url} inaccessible"),
                "model": self.config.model,
                "provider": "openai_compatible",
                "llm_ready": False,
                "ollama_ready": False,
            }
        except httpx.TimeoutException:
            return {
                "answer": "Le serveur LLM met trop de temps à répondre. Réessayez dans quelques instants.",
                "model": self.config.model,
                "provider": "openai_compatible",
                "llm_ready": False,
                "ollama_ready": False,
            }
        except Exception as exc:
            logger.warning("OpenAI-compatible generation failed: %s", exc)
            return {
                "answer": "Une erreur est survenue lors de l'appel au serveur LLM configuré.",
                "model": self.config.model,
                "provider": "openai_compatible",
                "llm_ready": False,
                "ollama_ready": False,
            }

    async def stream(
        self,
        messages: list[dict],
        client: httpx.AsyncClient | None = None,
    ) -> AsyncIterator[dict]:
        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            "stream": True,
        }

        async def _run(active: httpx.AsyncClient) -> AsyncIterator[dict]:
            async with active.stream(
                "POST",
                self._url,
                json=payload,
                headers=self._headers(),
                timeout=self.config.timeout_seconds,
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    raw = line.strip()
                    if not raw or not raw.startswith("data:"):
                        continue
                    data_str = raw[5:].strip()
                    if data_str == "[DONE]":
                        yield {"token": "", "done": True, "llm_ready": True, "ollama_ready": True}
                        return
                    chunk = json.loads(data_str)
                    choices = chunk.get("choices") or []
                    delta = choices[0].get("delta", {}) if choices else {}
                    token = delta.get("content", "")
                    if token:
                        yield {"token": token, "done": False, "llm_ready": True, "ollama_ready": True}
                yield {"token": "", "done": True, "llm_ready": True, "ollama_ready": True}

        try:
            if client is not None:
                async for evt in _run(client):
                    yield evt
            else:
                async with httpx.AsyncClient(timeout=self.config.timeout_seconds) as tmp:
                    async for evt in _run(tmp):
                        yield evt
        except httpx.ConnectError:
            yield {
                "token": _unavailable_message("openai_compatible", f"{self.config.base_url} inaccessible"),
                "done": True,
                "llm_ready": False,
                "ollama_ready": False,
            }
        except Exception as exc:
            logger.warning("OpenAI-compatible streaming failed: %s", exc)
            yield {
                "token": "Une erreur est survenue lors du streaming depuis le serveur LLM.",
                "done": True,
                "llm_ready": False,
                "ollama_ready": False,
            }


class ExtractiveOnlyProvider:
    """Mode sans LLM (CPU minimal / zéro GPU) : renvoie les meilleurs extraits RAG trouvés."""

    def __init__(self, config: LLMConfig) -> None:
        self.config = config

    @staticmethod
    def _extract_answer(messages: list[dict]) -> str:
        # Retrieve the last user prompt containing <contexte_documentaire>
        last_user = ""
        for msg in reversed(messages):
            if msg.get("role") == "user":
                last_user = msg.get("content", "")
                break
        if "<contexte_documentaire>" in last_user and "</contexte_documentaire>" in last_user:
            body = last_user.split("<contexte_documentaire>", 1)[1].split(
                "</contexte_documentaire>", 1
            )[0].strip()
            return (
                "Mode extractif (sans LLM actif) — voici les extraits les plus pertinents :\n\n"
                f"{body}"
            )
        return "Mode extractif actif : veuillez consulter les sources documentaires ci-dessous."

    async def generate(
        self,
        messages: list[dict],
        client: httpx.AsyncClient | None = None,
    ) -> dict:
        return {
            "answer": self._extract_answer(messages),
            "model": "extractive",
            "provider": "none",
            "llm_ready": True,
            "ollama_ready": True,
        }

    async def stream(
        self,
        messages: list[dict],
        client: httpx.AsyncClient | None = None,
    ) -> AsyncIterator[dict]:
        yield {
            "token": self._extract_answer(messages),
            "done": True,
            "llm_ready": True,
            "ollama_ready": True,
        }


def build_llm_provider(config: LLMConfig) -> LLMProvider:
    """Instancie dynamiquement l'adaptateur LLM selon la configuration de la banque."""
    provider = config.provider.strip().lower()
    if provider == "ollama":
        return OllamaProvider(config)
    if provider in {"openai_compatible", "openai", "vllm", "lmstudio", "litellm", "mistral", "groq"}:
        return OpenAICompatibleProvider(config)
    if provider in {"none", "extractive", "disabled"}:
        return ExtractiveOnlyProvider(config)
    raise ValueError(
        f"LLM provider non supporté : '{config.provider}'. "
        "Valeurs valides : ollama, openai_compatible (ou vllm/lmstudio/litellm/openai), none."
    )
