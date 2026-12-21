import re

# Patterns bancaires algériens et internationaux (Loi 18-07)
_IBAN_DZ = re.compile(r"\bDZ\s*\d{2}(?:\s*\d{4}){5}\b", re.IGNORECASE)
_RIB_20 = re.compile(r"\b\d{20}\b")
_CARD_16 = re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b")
_PIN_CVV = re.compile(r"\b(pin|cvv|cvc|code\s*secret)\s*[:=]?\s*\d{3,6}\b", re.IGNORECASE)


def sanitize_pii(text: str) -> tuple[str, bool]:
    """Masque les données bancaires sensibles avant tout appel LLM ou stockage.

    Retourne (texte_masqué, a_été_modifié).
    """
    cleaned = text
    cleaned = _IBAN_DZ.sub("[IBAN_MASQUÉ]", cleaned)
    cleaned = _RIB_20.sub("[RIB_MASQUÉ]", cleaned)
    cleaned = _CARD_16.sub("[CARTE_MASQUÉE]", cleaned)
    cleaned = _PIN_CVV.sub(r"\1 [CODE_MASQUÉ]", cleaned)
    return cleaned, (cleaned != text)
