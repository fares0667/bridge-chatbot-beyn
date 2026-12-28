from backend.security.pii import sanitize_pii


def test_masks_rib_contiguous_and_spaced():
    cleaned, masked, types = sanitize_pii("Mon RIB est 00100123000012345678")
    assert masked is True
    assert "rib" in types
    assert "[RIB_MASQUÉ]" in cleaned

    cleaned2, masked2, types2 = sanitize_pii("Mon RIB: 0010 0123 0000 1234 5678")
    assert masked2 is True
    assert "rib" in types2
    assert "[RIB_MASQUÉ]" in cleaned2


def test_masks_iban_card_nin_phone_email_secret():
    raw = (
        "IBAN DZ58 0010 0123 0000 1234 5678, carte 4532-1234-5678-9012, "
        "NIN 109901234567890123, tel +213 550 12 34 56, "
        "email yasmine@example.dz, code ta3i 4821"
    )
    cleaned, masked, types = sanitize_pii(raw)
    assert masked is True
    assert {"iban", "card", "nin", "phone", "email", "secret_code"}.issubset(set(types))
    assert "4532-1234-5678-9012" not in cleaned
    assert "yasmine@example.dz" not in cleaned
    assert "4821" not in cleaned


def test_clean_query_unchanged():
    query = "Quels sont les horaires d'ouverture de mon agence ?"
    cleaned, masked, types = sanitize_pii(query)
    assert cleaned == query
    assert masked is False
    assert types == []
