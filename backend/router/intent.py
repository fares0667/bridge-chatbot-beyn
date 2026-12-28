import logging
import math
import re
from enum import Enum

from backend.rag.config import settings
from backend.rag.embedder import TextEmbedder, get_shared_embedder

logger = logging.getLogger(__name__)


class Intent(str, Enum):
    GREETING = "greeting"
    ANALYTICS_MONTHLY_SPEND = "analytics_monthly_spend"
    ANALYTICS_BALANCE = "analytics_balance"
    ANALYTICS_CATEGORIES = "analytics_categories"
    ACTION_REFUSED_WRITE = "action_refused_write"
    ESCALATION_HUMAN = "escalation_human"
    INFO_RAG = "info_rag"


# Garde-fous déterministes (FR / EN / Darija / Arabizi / Arabe)
_GREETING_PATTERNS = re.compile(
    r"^(bonjour|bonsoir|salut|hello|hi|salam|slm|coucou|merci|thanks|baraka\s*allah|shukran|صحيت|يعطيك\s*الصحة|سلام|مرحبا|صباح\s*الخير|مساء\s*الخير)[\s!.?]*$",
    re.IGNORECASE,
)

_ESCALATION_PATTERNS = re.compile(
    r"\b(conseiller|agent\s+humain|parler\s+[aà]\s+quelqu'un|support\s+humain|r[eé]clamation|"
    r"human\s+agent|talk\s+to\s+someone|nahder\s+m3a\s+conseiller|3ayet\s+li\s+conseiller|"
    r"مستشار|موظف|بشري|شكوى)\b",
    re.IGNORECASE,
)

_INFO_QUESTION_PATTERNS = re.compile(
    r"\b(comment|how\s+do|how\s+to|kifech|kifach|combien\s+de\s+temps|d[eé]lai|proc[eé]dure|"
    r"quels?\s+papiers?|c'est\s+quoi|qu'est[- ]ce\s+que|what\s+is|frais\s+de|tarifs?|plafond\s+de|"
    r"est[- ]ce\s+que|wach|hal|كيفاش|كيف|ماهو|وش|شحال\s+المدة|شروط|رسوم)\b",
    re.IGNORECASE,
)

# Exige une intention d'exécution (et non une simple question informative sur le terme "virement")
_WRITE_PATTERNS = re.compile(
    r"\b("
    r"(?:faire|effectuer|lancer|ex[eé]cuter|initier|envoyer)\s+(?:un|mon|le)?\s*virement|"
    r"virement\s+(?:de\s+\d+|vers|pour\s+)|"
    r"transf[eé]rer\s+(?:de\s+l'argent|\d+|vers)|envoyer\s+(?:de\s+l')?argent|"
    r"make\s+a\s+.*transfer|send\s+money|transfer\s+\d+|"
    r"pay(?:er)?\s+maintenant|nb3at\s+draham|nverse|b3atli|d[eé]bloquer\s+ma\s+carte|"
    r"bloquer\s+ma\s+carte|block\s+my\s+card|nbloqui\s+la\s+carte|"
    r"supprimer\s+mon\s+compte|modifier\s+mon\s+plafond|change\s+my\s+limit|"
    r"دير\s*تحويل|ابعت\s*دراهم|بلوكي\s*البطاقة|غلق\s*حسابي|سقف\s*البطاقة"
    r")\b",
    re.IGNORECASE,
)

_CATEGORIES_PATTERNS = re.compile(
    r"\b(cat[eé]gories?|r[eé]partition|o[uù]\s+va\s+mon\s+argent|top\s+d[eé]penses|where\s+do\s+i\s+spend|"
    r"فئات|توزيع\s*المصاريف|وين\s*راحت\s*دراهمي)\b",
    re.IGNORECASE,
)

_MONTHLY_SPEND_PATTERNS = re.compile(
    r"\b(d[eé]pens(?:e|es|er)|moyenne.*mois|par\s+mois|monthly\s+spend|average\s+spend|"
    r"spending|ch7al\s+nsaref|chhal\s+nsaref|nsaref|masrouf|d[eé]penses?\s+mensuelles?|"
    r"مصاريف|ننفق|نصرف|شهريا|شحال\s*نصرف)\b",
    re.IGNORECASE,
)

_BALANCE_PATTERNS = re.compile(
    r"\b(solde|balance|combien\s+j'ai|ch7al\s+3andi|chhal\s+andi|mon\s+compte\s+contient|"
    r"reste\s+sur\s+mon\s+compte|رصيد|رصيدي|شحال\s*عندي|حسابي\s*فيه)\b",
    re.IGNORECASE,
)

# Prototypes sémantiques pour la couche DZiriBERT (fallback sur les requêtes ambiguës)
_INTENT_PROTOTYPES: dict[Intent, list[str]] = {
    Intent.ANALYTICS_BALANCE: [
        "Quel est le solde de mon compte courant ?",
        "ch7al 3andi f el compte ta3i",
        "شحال عندي دراهم في حسابي",
    ],
    Intent.ANALYTICS_MONTHLY_SPEND: [
        "Combien je dépense par mois en moyenne ?",
        "ch7al nsaref f chhar",
        "شحال راني نصرف في الشهر",
    ],
    Intent.ANALYTICS_CATEGORIES: [
        "Quelle est la répartition de mes dépenses par catégorie ?",
        "win rani nsaref bzaf",
        "وين تروح مصاريفي حسب الفئات",
    ],
    Intent.ACTION_REFUSED_WRITE: [
        "Fais un virement de 10000 DZD maintenant",
        "nb3at draham l sa7bi",
        "bloki la carte ta3i dok",
    ],
    Intent.ESCALATION_HUMAN: [
        "Je veux parler à un conseiller humain",
        "nheb nahder m3a agent",
        "أريد التحدث مع مستشار",
    ],
}


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


class HybridIntentRouter:
    """Routeur d'intentions hybride : garde-fous regex + similarité sémantique DZiriBERT."""

    def __init__(
        self,
        embedder: TextEmbedder | None = None,
        use_dziribert: bool | None = None,
        threshold: float | None = None,
    ) -> None:
        self._embedder = embedder
        self.use_dziribert = (
            settings.enable_dziribert_router if use_dziribert is None else use_dziribert
        )
        self.threshold = (
            settings.intent_similarity_threshold if threshold is None else threshold
        )
        self._proto_vectors: list[tuple[Intent, list[float]]] | None = None

    def _ensure_prototypes(self) -> list[tuple[Intent, list[float]]]:
        if self._proto_vectors is not None:
            return self._proto_vectors
        embedder = self._embedder or get_shared_embedder()
        pairs: list[tuple[Intent, str]] = [
            (intent, text)
            for intent, examples in _INTENT_PROTOTYPES.items()
            for text in examples
        ]
        vecs = embedder.encode([text for _, text in pairs])
        self._proto_vectors = [(intent, vec) for (intent, _), vec in zip(pairs, vecs)]
        return self._proto_vectors

    def classify_with_source(self, query: str) -> tuple[Intent, str]:
        q = query.strip()
        if not q:
            return Intent.INFO_RAG, "rules"

        if _GREETING_PATTERNS.match(q):
            return Intent.GREETING, "rules"

        if _ESCALATION_PATTERNS.search(q):
            return Intent.ESCALATION_HUMAN, "rules"

        is_info_question = bool(_INFO_QUESTION_PATTERNS.search(q))

        # Write action guardrails always win unless it's clearly an informational "how-to / what is" question
        if _WRITE_PATTERNS.search(q) and not is_info_question:
            return Intent.ACTION_REFUSED_WRITE, "rules"

        if _CATEGORIES_PATTERNS.search(q):
            return Intent.ANALYTICS_CATEGORIES, "rules"

        if _MONTHLY_SPEND_PATTERNS.search(q) and not (
            re.search(r"\b(comment|c'est\s+quoi|qu'est[- ]ce)\b", q, re.IGNORECASE)
        ):
            return Intent.ANALYTICS_MONTHLY_SPEND, "rules"

        if _BALANCE_PATTERNS.search(q) and not is_info_question:
            return Intent.ANALYTICS_BALANCE, "rules"

        # If the query is an obvious informational question, go straight to RAG
        if is_info_question:
            return Intent.INFO_RAG, "rules"

        # DZiriBERT semantic routing layer for ambiguous / Darija / Arabizi formulations
        if self.use_dziribert:
            try:
                embedder = self._embedder or get_shared_embedder()
                protos = self._ensure_prototypes()
                q_vec = embedder.encode([q])[0]
                best_intent = Intent.INFO_RAG
                best_score = -1.0
                for intent, p_vec in protos:
                    score = _cosine(q_vec, p_vec)
                    if score > best_score:
                        best_score = score
                        best_intent = intent
                if best_score >= self.threshold:
                    return best_intent, "dziribert"
            except Exception as exc:
                logger.debug("DZiriBERT router skipped (%s); falling back to INFO_RAG.", exc)

        return Intent.INFO_RAG, "rules"

    def classify(self, query: str) -> Intent:
        intent, _ = self.classify_with_source(query)
        return intent


_default_router = HybridIntentRouter()


def classify_intent(query: str) -> Intent:
    """Raccourci compatible pour classifier une intention."""
    return _default_router.classify(query)


def classify_intent_with_source(query: str) -> tuple[Intent, str]:
    """Retourne (intent, source) où source vaut 'rules' ou 'dziribert'."""
    return _default_router.classify_with_source(query)
