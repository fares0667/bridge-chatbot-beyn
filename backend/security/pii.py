import re

# Patterns bancaires algériens et internationaux (Loi 18-07)
_IBAN_DZ = re.compile(r"\bDZ[\s-]?\d{2}(?:[\s-]?\d{4}){5}\b", re.IGNORECASE)
_RIB_20_SEPARATED = re.compile(r"\b(?:\d[\s-]?){19}\d\b")
_CARD_16 = re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b")
_NIN_18 = re.compile(r"\b(?:1|2)\d{17}\b")
_PHONE_DZ = re.compile(r"(?:\+213|00213|0)[\s.-]?[567](?:[\s.-]?\d{2}){4}\b")
_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PIN_CVV = re.compile(
    r"\b(pin|cvv|cvc|otp|code\s*secret|code\s*pin|code\s*carte|code\s+ta3(?:i|ek)?|mot\s+de\s+passe|password)"
    r"\s*(?:est|huwa|c'est|[:=])?\s*(\d{3,8})\b",
    re.IGNORECASE,
)


def sanitize_pii(text: str) -> tuple[str, bool, list[str]]:
    """Masque les données bancaires et personnelles sensibles (Loi 18-07).

    Retourne (texte_masqué, a_été_modifié, types_détectés).
    """
    cleaned = text
    detected: list[str] = []

    def apply(pattern: re.Pattern[str], replacement: str, label: str) -> None:
        nonlocal cleaned
        updated, count = pattern.subn(replacement, cleaned)
        if count > 0:
            cleaned = updated
            detected.append(label)

    # Order matters: longest identifiers first to avoid partial masking of RIB/NIN as 16-digit cards
    apply(_IBAN_DZ, "[IBAN_MASQUÉ]", "iban")
    apply(_RIB_20_SEPARATED, "[RIB_MASQUÉ]", "rib")
    apply(_NIN_18, "[NIN_MASQUÉ]", "nin")
    apply(_CARD_16, "[CARTE_MASQUÉE]", "card")
    apply(_EMAIL, "[EMAIL_MASQUÉ]", "email")
    apply(_PHONE_DZ, "[TELEPHONE_MASQUÉ]", "phone")
    apply(_PIN_CVV, r"\1 [CODE_MASQUÉ]", "secret_code")

    return cleaned, (len(detected) > 0), detected
