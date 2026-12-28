import logging
import math
import re
import threading
import zlib
from typing import Protocol

import httpx

from backend.rag.config import settings

logger = logging.getLogger(__name__)

# Normalisation légère spécifique Darija / Arabizi (ADR-002)
_REPEATED_CHARS = re.compile(r"(.)\1{2,}")
_ARABIC_TATWEEL = re.compile(r"\u0640")
_ARABIC_DIACRITICS = re.compile(r"[\u064B-\u0652]")
_TOKEN_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9\u0600-\u06FF]+")
_TOKEN_SYNONYMS = {
    "chhal": "ch7al",
    "kifach": "kifech",
    "kifache": "kifech",
    "kifeh": "kifech",
    "andi": "3andi",
    "b3at": "nb3at",
    "nverser": "virement",
    "nverse": "virement",
}


def normalize_dz_text(text: str) -> str:
    """Normalisation légère FR / Arabe / Darija / Arabizi sans perte sémantique."""
    cleaned = text.strip()
    if not cleaned:
        return ""
    cleaned = _ARABIC_TATWEEL.sub("", cleaned)
    cleaned = _ARABIC_DIACRITICS.sub("", cleaned)
    cleaned = _REPEATED_CHARS.sub(r"\1\1", cleaned)

    tokens = []
    for raw in cleaned.split():
        low = raw.lower()
        tokens.append(_TOKEN_SYNONYMS.get(low, raw))
    return " ".join(tokens)


class TextEmbedder(Protocol):
    dimension: int
    provider_name: str
    model_name: str

    def encode(self, texts: list[str]) -> list[list[float]]: ...


class DZiriBertEmbedder:
    """Encodeur dense Hugging Face (par défaut DZiriBERT alger-ia/dziribert) avec mean pooling L2."""

    provider_name = "huggingface"

    def __init__(
        self,
        model_name: str | None = None,
        max_length: int | None = None,
        local_files_only: bool | None = None,
    ) -> None:
        self.model_name = model_name or settings.embedding_model
        self.max_length = max_length or settings.embedding_max_length
        self.local_files_only = (
            settings.embedding_local_files_only
            if local_files_only is None
            else local_files_only
        )
        self._lock = threading.Lock()
        self._tokenizer = None
        self._model = None
        self._torch = None
        self._device = "cpu"
        self.dimension: int = settings.embedding_dimension or 768

    def _load(self) -> None:
        if self._model is not None:
            return
        with self._lock:
            if self._model is not None:
                return
            import torch
            from transformers import AutoModel, AutoTokenizer

            self._torch = torch
            self._device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info("Loading Hugging Face encoder '%s' on %s...", self.model_name, self._device)
            self._tokenizer = AutoTokenizer.from_pretrained(
                self.model_name, local_files_only=self.local_files_only
            )
            self._model = AutoModel.from_pretrained(
                self.model_name, local_files_only=self.local_files_only
            )
            self._model.to(self._device)
            self._model.eval()
            self.dimension = int(self._model.config.hidden_size)

    def encode(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        self._load()
        assert self._torch is not None and self._tokenizer is not None and self._model is not None

        normalized = [normalize_dz_text(t) for t in texts]
        with self._torch.no_grad():
            encoded = self._tokenizer(
                normalized,
                padding=True,
                truncation=True,
                max_length=self.max_length,
                return_tensors="pt",
            )
            encoded = {k: v.to(self._device) for k, v in encoded.items()}
            outputs = self._model(**encoded)
            token_embeddings = outputs.last_hidden_state
            attention_mask = (
                encoded["attention_mask"].unsqueeze(-1).expand(token_embeddings.size()).float()
            )
            summed = self._torch.sum(token_embeddings * attention_mask, dim=1)
            counts = self._torch.clamp(attention_mask.sum(dim=1), min=1e-9)
            pooled = summed / counts
            pooled = self._torch.nn.functional.normalize(pooled, p=2, dim=1)
            return pooled.cpu().tolist()

    def encode_one(self, text: str) -> list[float]:
        return self.encode([text])[0]


class OpenAICompatibleEmbedder:
    """Adaptateur /v1/embeddings (OpenAI, vLLM, LiteLLM, Infinity, TEI, passerelle banque)."""

    provider_name = "openai_compatible"

    def __init__(
        self,
        model_name: str,
        base_url: str,
        api_key: str | None = None,
        dimension: int | None = None,
        timeout_seconds: float = 30.0,
    ) -> None:
        self.model_name = model_name
        base = base_url.rstrip("/")
        if base.endswith("/embeddings"):
            self._url = base
        elif base.endswith("/v1"):
            self._url = f"{base}/embeddings"
        else:
            self._url = f"{base}/v1/embeddings"
        self.api_key = api_key
        self.timeout_seconds = timeout_seconds
        self.dimension = dimension or 1536

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def encode(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        normalized = [normalize_dz_text(t) for t in texts]
        with httpx.Client(timeout=self.timeout_seconds) as client:
            resp = client.post(
                self._url,
                json={"model": self.model_name, "input": normalized},
                headers=self._headers(),
            )
            resp.raise_for_status()
            data = resp.json().get("data", [])
            data.sort(key=lambda item: item.get("index", 0))
            vectors = [item["embedding"] for item in data]
            if vectors:
                self.dimension = len(vectors[0])
            return vectors


class OllamaEmbedder:
    """Adaptateur Ollama embeddings (/api/embed) pour déploiement 100% local léger."""

    provider_name = "ollama"

    def __init__(
        self,
        model_name: str,
        base_url: str,
        dimension: int | None = None,
        timeout_seconds: float = 30.0,
    ) -> None:
        self.model_name = model_name
        self._url = f"{base_url.rstrip('/')}/api/embed"
        self.timeout_seconds = timeout_seconds
        self.dimension = dimension or 768

    def encode(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        normalized = [normalize_dz_text(t) for t in texts]
        with httpx.Client(timeout=self.timeout_seconds) as client:
            resp = client.post(
                self._url,
                json={"model": self.model_name, "input": normalized},
            )
            resp.raise_for_status()
            vectors = resp.json().get("embeddings", [])
            if vectors:
                self.dimension = len(vectors[0])
            return vectors


class HashEmbedder:
    """Mode ultra-léger sans PyTorch/GPU (feature hashing L2-normalisé) pour ressources limitées."""

    provider_name = "hash"

    def __init__(self, dimension: int = 384, model_name: str = "hashed-tfidf-lite") -> None:
        self.dimension = dimension
        self.model_name = model_name

    def _encode_single(self, text: str) -> list[float]:
        vec = [0.0] * self.dimension
        tokens = _TOKEN_RE.findall(normalize_dz_text(text).lower())
        if not tokens:
            return vec
        # Unigrams + character trigrams for Darija/Arabizi robustness
        features = list(tokens)
        for tok in tokens:
            if len(tok) >= 4:
                for i in range(len(tok) - 2):
                    features.append(tok[i : i + 3])
        for feat in features:
            idx = zlib.crc32(feat.encode("utf-8")) % self.dimension
            vec[idx] += 1.0
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def encode(self, texts: list[str]) -> list[list[float]]:
        return [self._encode_single(t) for t in texts]


def build_embedder(
    provider: str | None = None,
    model_name: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
    dimension: int | None = None,
) -> TextEmbedder:
    """Fabrique d'embedder agnostique au fournisseur (marque blanche)."""
    selected = (provider or settings.embedding_provider).strip().lower()
    chosen_model = model_name or settings.embedding_model
    chosen_url = base_url or settings.embedding_base_url or settings.ollama_url
    chosen_key = api_key if api_key is not None else settings.embedding_api_key
    chosen_dim = dimension if dimension is not None else settings.embedding_dimension

    if selected in {"huggingface", "hf", "dziribert", "transformers"}:
        return DZiriBertEmbedder(model_name=chosen_model)
    if selected in {"openai_compatible", "openai", "vllm", "litellm", "infinity", "tei"}:
        if not (base_url or settings.embedding_base_url):
            raise ValueError(
                "EMBEDDING_BASE_URL est requis pour EMBEDDING_PROVIDER='openai_compatible'."
            )
        return OpenAICompatibleEmbedder(
            model_name=chosen_model,
            base_url=base_url or settings.embedding_base_url or "",
            api_key=chosen_key,
            dimension=chosen_dim,
        )
    if selected == "ollama":
        return OllamaEmbedder(
            model_name=chosen_model,
            base_url=chosen_url,
            dimension=chosen_dim,
        )
    if selected in {"hash", "light", "lite", "sparse_only"}:
        return HashEmbedder(dimension=chosen_dim or 384)
    raise ValueError(
        f"EMBEDDING_PROVIDER non supporté : '{selected}'. "
        "Valeurs valides : huggingface, openai_compatible, ollama, hash."
    )


_shared_embedder: TextEmbedder | None = None
_shared_lock = threading.Lock()


def get_shared_embedder() -> TextEmbedder:
    global _shared_embedder
    if _shared_embedder is None:
        with _shared_lock:
            if _shared_embedder is None:
                _shared_embedder = build_embedder()
    return _shared_embedder
