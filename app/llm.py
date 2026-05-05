from typing import Dict, List

import ollama

from app.config import settings

_SYSTEM = (
    "You are a helpful assistant. Answer the question using ONLY the provided context. "
    "If the context does not contain enough information, say so clearly. "
    "Always mention which source documents you used."
)

def generate_answer(query: str, chunks: List[Dict]) -> str: 
    context = "\n\n---\n\n".join(
        f"[Source: {c['source']}]\n{c['text']}" for c in chunks
    )

    prompt = f"{_SYSTEM}\n\nContext:\n{context}\n\nQuestion: {query}\n\nAnswer:"

    response = ollama.generate(model=settings.llm_model, prompt=prompt)

    return response.response