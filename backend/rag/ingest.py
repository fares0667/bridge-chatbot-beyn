import argparse
import json
import logging
import re
from pathlib import Path

import httpx
from bs4 import BeautifulSoup
from pypdf import PdfReader

from backend.rag.config import settings
from backend.rag.store import DocumentChunk, QdrantRAGStore

logger = logging.getLogger(__name__)

_REPO_ROOT = Path(__file__).resolve().parents[2]


def chunk_text(
    text: str,
    size: int = settings.chunk_size,
    overlap: int = settings.chunk_overlap,
) -> list[str]:
    """Découpe le texte en préservant les titres, listes et tableaux Markdown."""
    normalized = text.replace("\r\n", "\n").strip()
    if not normalized:
        return []
    if len(normalized) <= size:
        return [normalized]

    # Split on blank lines / section breaks first to keep Markdown blocks intact
    blocks = [b.strip() for b in re.split(r"\n{2,}", normalized) if b.strip()]
    chunks: list[str] = []
    current = ""

    def flush_current() -> None:
        nonlocal current
        if current.strip():
            chunks.append(current.strip())
        current = ""

    for block in blocks:
        # If a single block exceeds `size`, split on lines or sentences cleanly
        if len(block) > size:
            flush_current()
            lines = [ln.rstrip() for ln in block.split("\n") if ln.strip()]
            buf = ""
            for line in lines:
                candidate = f"{buf}\n{line}".strip() if buf else line
                if len(candidate) <= size:
                    buf = candidate
                else:
                    if buf:
                        chunks.append(buf)
                    if len(line) <= size:
                        buf = line
                    else:
                        # Hard sentence/space fallback for very long single lines
                        start = 0
                        while start < len(line):
                            end = min(start + size, len(line))
                            if end < len(line):
                                split_at = max(
                                    line.rfind(". ", start, end),
                                    line.rfind("? ", start, end),
                                    line.rfind("! ", start, end),
                                )
                                if split_at > start + size // 2:
                                    end = split_at + 1
                                else:
                                    space_at = line.rfind(" ", start, end)
                                    if space_at > start:
                                        end = space_at
                            piece = line[start:end].strip()
                            if piece:
                                chunks.append(piece)
                            if end >= len(line):
                                break
                            start = max(end - overlap, start + 1)
                        buf = ""
            if buf:
                chunks.append(buf)
            continue

        candidate = f"{current}\n\n{block}".strip() if current else block
        if len(candidate) <= size:
            current = candidate
        else:
            prev_tail = current[-overlap:].strip() if (overlap > 0 and len(current) > overlap) else ""
            flush_current()
            # Keep minimal trailing overlap only if it fits cleanly without breaking Markdown tables
            if prev_tail and "|" not in prev_tail and len(prev_tail) + len(block) + 2 <= size:
                current = f"{prev_tail}\n\n{block}".strip()
            else:
                current = block

    flush_current()
    return chunks


def load_jsonl(path: Path, tenant_id: str) -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []
    with path.open("r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            raw = line.strip()
            if not raw:
                continue
            try:
                item = json.loads(raw)
            except json.JSONDecodeError as exc:
                logger.warning("Skipping invalid JSONL line %d in %s: %s", idx + 1, path.name, exc)
                continue

            if "question" in item and ("reponse" in item or "answer" in item):
                answer = item.get("reponse") or item.get("answer") or ""
                text = f"Question: {item['question']}\nRéponse: {answer}"
                title = str(item["question"])
            else:
                text = (
                    item.get("text")
                    or item.get("contenu")
                    or item.get("content")
                    or json.dumps(item, ensure_ascii=False)
                )
                title = str(item.get("titre") or item.get("title") or "")

            category = str(item.get("categorie") or item.get("category") or "")
            doc_id = str(item.get("id") or idx)
            for part_idx, part in enumerate(chunk_text(str(text))):
                chunks.append(
                    DocumentChunk(
                        text=part,
                        source=path.name,
                        tenant_id=tenant_id,
                        title=title,
                        category=category,
                        doc_id=f"{doc_id}-{part_idx}",
                    )
                )
    return chunks


def load_pdf(path: Path, tenant_id: str) -> list[DocumentChunk]:
    reader = PdfReader(str(path))
    chunks: list[DocumentChunk] = []
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        for idx, part in enumerate(chunk_text(text)):
            chunks.append(
                DocumentChunk(
                    text=part,
                    source=path.name,
                    tenant_id=tenant_id,
                    title=f"{path.stem} (p.{page_num})",
                    doc_id=f"p{page_num}-{idx}",
                )
            )
    return chunks


def load_markdown(path: Path, tenant_id: str) -> list[DocumentChunk]:
    text = path.read_text(encoding="utf-8")
    return [
        DocumentChunk(
            text=part,
            source=path.name,
            tenant_id=tenant_id,
            title=path.stem,
            doc_id=str(idx),
        )
        for idx, part in enumerate(chunk_text(text))
    ]


def load_url(url: str, tenant_id: str) -> list[DocumentChunk]:
    resp = httpx.get(url, timeout=15.0, follow_redirects=True)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else url
    text = soup.get_text(separator="\n")
    return [
        DocumentChunk(
            text=part,
            source=url,
            tenant_id=tenant_id,
            title=title,
            doc_id=str(idx),
        )
        for idx, part in enumerate(chunk_text(text))
    ]


def load_source(source: str, tenant_id: str) -> list[DocumentChunk]:
    if source.startswith("http://") or source.startswith("https://"):
        return load_url(source, tenant_id)
    path = Path(source)
    if not path.exists():
        raise FileNotFoundError(f"Source introuvable : {source}")
    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        return load_jsonl(path, tenant_id)
    if suffix == ".pdf":
        return load_pdf(path, tenant_id)
    if suffix in {".md", ".txt"}:
        return load_markdown(path, tenant_id)
    raise ValueError(f"Format non supporté : {suffix}")


def ingest_source(source: str, tenant_id: str) -> int:
    store = QdrantRAGStore()
    chunks = load_source(source, tenant_id)
    return store.upsert_chunks(chunks)


def bootstrap_all(tenant_id: str = "BRIDGE") -> dict[str, int]:
    """Ingère bridge_faq.jsonl + WIMPY-KB/rag/*.jsonl dans Qdrant avec déduplication."""
    store = QdrantRAGStore()
    sources = [
        _REPO_ROOT / "backend" / "data" / "bridge_faq.jsonl",
        _REPO_ROOT / "WIMPY-KB" / "rag" / "wimpy_faq.jsonl",
        _REPO_ROOT / "WIMPY-KB" / "rag" / "wimpy_kb.jsonl",
    ]
    report: dict[str, int] = {}
    for path in sources:
        if not path.exists():
            logger.warning("Bootstrap source missing, skipped: %s", path)
            continue
        chunks = load_jsonl(path, tenant_id=tenant_id)
        count = store.upsert_chunks(chunks)
        report[path.name] = count
    return report


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(
        description="Ingestion Qdrant hybride multi-tenant (PDF, JSONL, MD, URL, --bootstrap-all)"
    )
    parser.add_argument("--source", help="Chemin fichier ou URL à indexer")
    parser.add_argument(
        "--bootstrap-all",
        action="store_true",
        help="Indexe bridge_faq.jsonl et WIMPY-KB/rag/*.jsonl",
    )
    parser.add_argument(
        "--tenant",
        default="BRIDGE",
        help="Identifiant banque (ex: BRIDGE, BNA, BEA, BDL, WIMPY)",
    )
    args = parser.parse_args()

    if args.bootstrap_all:
        summary = bootstrap_all(tenant_id=args.tenant)
        total = sum(summary.values())
        print(f"Bootstrap terminé ({total} chunks indexés pour tenant={args.tenant}): {summary}")
    elif args.source:
        count = ingest_source(args.source, args.tenant)
        print(f"{count} chunks indexés dans Qdrant pour tenant={args.tenant} depuis {args.source}")
    else:
        parser.error("Spécifie --source <chemin|url> ou --bootstrap-all")
