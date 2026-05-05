from typing import Dict, List, Optional

import ollama

from app.config import settings
from app.ingest import get_collection

def retrieve(query: str, top_k: Optional[int] = None) -> List[Dict]:
    k = top_k or settings.top_k

    collection = get_collection()
    if collection.count() == 0: 
        return []
    
    k = min(k, collection.count())

    query_embedding = ollama.embeddings(
        model=settings.embed_model, 
        prompt=query
    ).embedding

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
        include=["documents","metadatas", "distances"],
    )

    return [
        {
            "text": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "score": round(max(0.0, 1.0 - results["distances"][0][i]), 3),
        }
        for i in range(len(results["documents"][0]))
    ]