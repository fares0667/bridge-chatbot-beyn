import re
from enum import Enum


class Intent(str, Enum):
    ANALYTICS_MONTHLY_SPEND = "analytics_monthly_spend"
    ANALYTICS_BALANCE = "analytics_balance"
    ANALYTICS_CATEGORIES = "analytics_categories"
    ACTION_REFUSED_WRITE = "action_refused_write"
    INFO_RAG = "info_rag"


_WRITE_PATTERNS = re.compile(
    r"\b("
    r"virement|transf[eé]r(?:er|t)|envoyer\s+(?:de\s+l')?argent|transfer\s+to|make\s+a\s+.*transfer|"
    r"send\s+money|pay(?:er)?\s+maintenant|nb3at\s+draham|nverse|b3atli|"
    r"bloquer\s+ma\s+carte|block\s+my\s+card|nbloqui\s+la\s+carte|supprimer\s+mon\s+compte|"
    r"modifier\s+mon\s+plafond|change\s+my\s+limit"
    r")\b",
    re.IGNORECASE,
)

# Distinguish informational "how do I block my card?" from action "block my card now"
_HOW_TO_PATTERNS = re.compile(
    r"\b(comment|how\s+do|how\s+to|kifech|kifach|combien\s+de\s+temps|d[eé]lai|proc[eé]dure|quels?\s+papiers?)\b",
    re.IGNORECASE,
)

_MONTHLY_SPEND_PATTERNS = re.compile(
    r"\b("
    r"d[eé]pens(?:e|es|er)|moyenne.*mois|par\s+mois|monthly\s+spend|average\s+spend|"
    r"spending|ch7al\s+nsaref|chhal\s+nsaref|nsaref|masrouf|dépenses?\s+mensuelles?"
    r")\b",
    re.IGNORECASE,
)

_BALANCE_PATTERNS = re.compile(
    r"\b(solde|balance|combien\s+j'ai|ch7al\s+3andi|chhal\s+andi|mon\s+compte\s+contient|reste\s+sur\s+mon\s+compte)\b",
    re.IGNORECASE,
)

_CATEGORIES_PATTERNS = re.compile(
    r"\b(cat[eé]gories?|r[eé]partition|o[uù]\s+va\s+mon\s+argent|top\s+d[eé]penses|where\s+do\s+i\s+spend)\b",
    re.IGNORECASE,
)


def classify_intent(query: str) -> Intent:
    """Routeur d'intention rapide multilingue (FR / EN / Darija / Arabizi)."""
    q = query.strip()
    is_how_to = bool(_HOW_TO_PATTERNS.search(q))

    # Informational questions like "Comment bloquer ma carte ?" go to RAG
    if _WRITE_PATTERNS.search(q) and not is_how_to:
        return Intent.ACTION_REFUSED_WRITE

    if _CATEGORIES_PATTERNS.search(q):
        return Intent.ANALYTICS_CATEGORIES

    if _MONTHLY_SPEND_PATTERNS.search(q):
        return Intent.ANALYTICS_MONTHLY_SPEND

    if _BALANCE_PATTERNS.search(q):
        return Intent.ANALYTICS_BALANCE

    return Intent.INFO_RAG
