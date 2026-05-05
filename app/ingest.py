from pathlib import Path
from typing import List

import chromadb
import ollama

from app.config import settings


def _load_file(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        import pypdf
        reader = pypdf.PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8")


def _chunk_text(text: str) -> List[str]:
    words = text.split()
    step = max(1, settings.chunk_size - settings.chunk_overlap)
    chunks = []
    for i in range(0, len(words), step):
        chunk = " ".join(words[i : i + settings.chunk_size])
        if chunk.strip():
            chunks.append(chunk)
    return chunks


def get_collection() -> chromadb.Collection:
    client = chromadb.PersistentClient(path=settings.chroma_path)
    return client.get_or_create_collection("documents")


def ingest(file_path: str) -> int:
    path = Path(file_path)
    text = _load_file(path)
    chunks = _chunk_text(text)

    if not chunks:
        return 0

    doc_name = path.name
    ids = [f"{doc_name}::{i}" for i in range(len(chunks))]
    embeddings = [
        ollama.embeddings(model=settings.embed_model, prompt=chunk).embedding
        for chunk in chunks
    ]
    metadatas = [{"source": doc_name, "chunk": i} for i in range(len(chunks))]

    get_collection().upsert(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas,
    )
    return len(chunks)
