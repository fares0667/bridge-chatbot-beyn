import argparse
import json
from pathlib import Path

import httpx
from bs4 import BeautifulSoup
from pypdf import PdfReader

from backend.rag.config import settings
from backend.rag.store import DocumentChunk, QdrantRAGStore


def chunk_text(text: str, size: int = settings.chunk_size, overlap: int = settings.chunk_overlap) -> list[str]:
    """Découpe le texte en respectant les limites de mots et de phrases."""
    clean = " ".join(text.split())
    if not clean:
        return []
    if len(clean) <= size:
        return [clean]

    chunks: list[str] = []
    start = 0
    while start < len(clean):
        end = min(start + size, len(clean))
        if end < len(clean):
            # Privilégier une fin de phrase, sinon un espace
            split_at = max(clean.rfind(". ", start, end), clean.rfind("? ", start, end), clean.rfind("! ", start, end))
            if split_at > start + size // 2:
                end = split_at + 1
            else:
                space_at = clean.rfind(" ", start, end)
                if space_at > start:
                    end = space_at

        piece = clean[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(clean):
            break
        start = max(end - overlap, start + 1)
    return chunks


def load_jsonl(path: Path, tenant_id: str) -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []
    with path.open("r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            # Support both KB format (text/contenu/titre) and FAQ format (question/reponse)
            if "question" in item and "reponse" in item:
                text = f"Question: {item['question']}\nRéponse: {item['reponse']}"
                title = item["question"]
            else:
                text = item.get("text") or item.get("contenu") or item.get("content") or json.dumps(item, ensure_ascii=False)
                title = item.get("titre") or item.get("title") or ""

            for part in chunk_text(text):
                chunks.append(
                    DocumentChunk(
                        text=part,
                        source=path.name,
                        tenant_id=tenant_id,
                        title=title,
                        category=item.get("categorie") or item.get("category") or "",
                        doc_id=str(item.get("id") or idx),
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
    text = soup.get_text(separator=" ")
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


def ingest_source(source: str, tenant_id: str) -> int:
    store = QdrantRAGStore()
    if source.startswith("http://") or source.startswith("https://"):
        chunks = load_url(source, tenant_id)
    else:
        path = Path(source)
        if not path.exists():
            raise FileNotFoundError(f"Source introuvable : {source}")
        suffix = path.suffix.lower()
        if suffix == ".jsonl":
            chunks = load_jsonl(path, tenant_id)
        elif suffix == ".pdf":
            chunks = load_pdf(path, tenant_id)
        elif suffix in {".md", ".txt"}:
            chunks = load_markdown(path, tenant_id)
        else:
            raise ValueError(f"Format non supporté : {suffix}")

    return store.upsert_chunks(chunks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingestion Qdrant multi-tenant (PDF, JSONL, MD, URL)")
    parser.add_argument("--source", required=True, help="Chemin fichier ou URL à indexer")
    parser.add_argument("--tenant", default="BRIDGE", help="Identifiant banque (ex: BRIDGE, BNA, BEA)")
    args = parser.parse_args()

    count = ingest_source(args.source, args.tenant)
    print(f"{count} chunks indexés dans Qdrant pour tenant={args.tenant} depuis {args.source}")
