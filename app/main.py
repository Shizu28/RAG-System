import os
import tempfile

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.ingest import ingest
from app.llm import generate_answer
from app.retriever import retrieve

app = FastAPI(
    title="PyDemoRAG",
    description="Lokales RAG mit Ollama und ChromaDB",
    version="1.0.0"
)

class QueryRequest(BaseModel):
    question: str
    top_k: int = 3


class QueryResponse(BaseModel): 
    answer: str
    sources: list[str]
    chunks_used: int


@app.get("/health")
def health(): 
    return {"status": "OK"}

@app.post("/ingest")
async def ingest_document(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename or "upload.txt")[1] or ".txt"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try: 
        n_chunks = ingest(tmp_path)
    finally:
        os.unlink(tmp_path)
    return {"filename": file.filename, "chunks_stored": n_chunks}


@app.post("/query")
def query_documents(req: QueryRequest):
    chunks = retrieve(req.question, top_k=req.top_k)
    if not chunks:
        raise HTTPException(status_code=404, detail="Kein Dokument indexiert.")
    answer = generate_answer(req.question, chunks)
    sources = list(dict.fromkeys(c["source"] for c in chunks))
    return QueryResponse(answer=answer, sources=sources, chunks_used=len(chunks))