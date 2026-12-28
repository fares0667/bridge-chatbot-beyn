from pathlib import Path

from backend.rag.embedder import normalize_dz_text
from backend.rag.ingest import chunk_text, load_jsonl
from backend.rag.sparse import compute_sparse_vector


def test_chunk_text_preserves_markdown_structure():
    doc = (
        "# Tarifs CIB\n\n"
        "| Service | Tarif |\n"
        "| --- | --- |\n"
        "| Retrait | 30 DZD |\n\n"
        "- Délai: immédiat\n"
        "- Support: 24/7"
    )
    chunks = chunk_text(doc, size=120, overlap=20)
    assert len(chunks) >= 1
    joined = "\n\n".join(chunks)
    assert "| Retrait | 30 DZD |" in joined
    assert "- Délai: immédiat" in joined


def test_load_jsonl_skips_malformed_lines(tmp_path: Path):
    p = tmp_path / "faq.jsonl"
    p.write_text(
        '{"id": "1", "question": "Q1?", "reponse": "A1"}\n'
        '{invalid json line}\n'
        '{"id": "2", "titre": "WimPay", "contenu": "Paiement QR code"}\n',
        encoding="utf-8",
    )
    chunks = load_jsonl(p, tenant_id="BRIDGE")
    assert len(chunks) == 2
    assert chunks[0].tenant_id == "BRIDGE"
    assert chunks[1].title == "WimPay"
    assert "QR code" in chunks[1].text


def test_normalize_dz_text_and_sparse_determinism():
    assert normalize_dz_text("chhal   kifach   salaaaam") == "ch7al kifech salaam"
    idx1, val1 = compute_sparse_vector("Paiement SATIM CIB WimPay شحال")
    idx2, val2 = compute_sparse_vector("Paiement SATIM CIB WimPay شحال")
    assert idx1 == idx2
    assert val1 == val2
    assert len(idx1) > 0
