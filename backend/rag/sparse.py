import math
import re
import zlib
from collections import Counter

from backend.rag.config import settings
from backend.rag.embedder import normalize_dz_text

# Capture Latin words (with accents/Arabizi digits like ch7al, ta3i), acronyms, and Arabic script
_TOKEN_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9\u0600-\u06FF]+")

_STOPWORDS = frozenset(
    {
        "le", "la", "les", "un", "une", "des", "du", "de", "d", "l", "et", "ou",
        "est", "sont", "a", "au", "aux", "en", "dans", "pour", "par", "sur", "avec",
        "ce", "cet", "cette", "ces", "mon", "ma", "mes", "ton", "ta", "tes", "son",
        "sa", "ses", "nos", "vos", "je", "tu", "il", "elle", "nous", "vous", "ils",
        "que", "qui", "quoi", "ne", "pas", "plus", "the", "is", "are", "to", "of",
        "for", "in", "on", "my", "your", "how", "what", "and", "or", "من", "في", "على", "هو", "هي", "مع",
    }
)


def tokenize_multilingual(text: str) -> list[str]:
    normalized = normalize_dz_text(text).lower()
    tokens = _TOKEN_RE.findall(normalized)
    return [t for t in tokens if len(t) >= 2 and t not in _STOPWORDS]


def compute_sparse_vector(
    text: str,
    vocab_size: int | None = None,
) -> tuple[list[int], list[float]]:
    """Construit un vecteur sparse déterministe (BM25-like TF sublinéaire) pour Qdrant."""
    size = vocab_size or settings.sparse_vocab_size
    tokens = tokenize_multilingual(text)
    if not tokens:
        return [], []

    counts = Counter(tokens)
    weights_by_idx: dict[int, float] = {}
    for token, tf in counts.items():
        idx = zlib.crc32(token.encode("utf-8")) % size
        # Sublinear TF weighting (favors exact acronym hits like SATIM, CIB, RIB, WimPay)
        weight = 1.0 + math.log(tf)
        weights_by_idx[idx] = weights_by_idx.get(idx, 0.0) + weight

    norm = math.sqrt(sum(v * v for v in weights_by_idx.values())) or 1.0
    sorted_items = sorted(weights_by_idx.items())
    indices = [idx for idx, _ in sorted_items]
    values = [round(val / norm, 6) for _, val in sorted_items]
    return indices, values
