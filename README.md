# PyDemoRAG

A local **Retrieval-Augmented Generation (RAG)** system built in Python.  
Upload PDF or TXT documents, ask questions in natural language, get grounded answers — **100% local, no API keys, no cloud.**

---

## Architecture

```
Browser
   │
   │  http://localhost:8501
   ▼
┌─────────────┐
│  Streamlit  │  ← ui.py – Frontend (file upload, question input, answer display)
│  (ui.py)    │
└──────┬──────┘
       │  HTTP requests (localhost:8000)
       │
┌──────▼──────┐
│   FastAPI   │  ← app/main.py – Backend (REST API)
│  (main.py)  │
└──────┬──────┘
       │
   ┌───┴────────────────┐
   │                    │
┌──▼──────┐      ┌──────▼──────┐
│ ChromaDB│      │   Ollama    │
│ (lokal) │      │  (lokal)    │
│ Vektoren│      │ LLM + Embed │
└─────────┘      └─────────────┘
```

| Component | Technology | Purpose |
|---|---|---|
| Frontend | Streamlit | UI – upload, query, display |
| Backend | FastAPI + uvicorn | REST API, business logic |
| Vector DB | ChromaDB | Stores embeddings persistently on disk |
| Embeddings | Ollama `nomic-embed-text` | Converts text to vectors |
| LLM | Ollama `llama3.1:8b` | Generates grounded answers |

---

## How RAG Works

```
INGESTION (offline)
  Document → chunks → embeddings → ChromaDB

QUERY (at request time)
  Question → embedding → similarity search → top-k chunks → LLM prompt → answer
```

The key insight: the LLM never answers from memory alone. It receives the most relevant text chunks as context and is explicitly instructed to only use that context — which dramatically reduces hallucinations.

---

## Prerequisites

1. **Python 3.11+**
2. **Ollama** running locally — [download](https://ollama.com)

```bash
ollama pull nomic-embed-text   # embedding model
ollama pull llama3.1:8b        # generation model
```

---

## Setup

```bash
# Install dependencies
pip install -r requirements.txt
pip install streamlit
```

---

## Running the App

Two terminals are required simultaneously:

**Terminal 1 – FastAPI Backend:**
```bash
uvicorn app.main:app --reload
# → http://localhost:8000
# → API docs at http://localhost:8000/docs
```

**Terminal 2 – Streamlit Frontend:**
```bash
streamlit run ui.py
# → http://localhost:8501
```

---

## API Endpoints

| Method | Route | Description |
|---|---|---|
| GET | `/health` | Liveness check |
| POST | `/ingest` | Upload a PDF or TXT file to index |
| POST | `/query` | Ask a question, get a grounded answer |

Full interactive docs at **http://localhost:8000/docs**

---

## Project Structure

```
PyDemoRAG/
├── app/
│   ├── __init__.py
│   ├── config.py      # Settings (models, chunk size, top_k)
│   ├── ingest.py      # Load → chunk → embed → store in ChromaDB
│   ├── retriever.py   # Embed query → similarity search → top-k chunks
│   ├── llm.py         # Build RAG prompt → generate answer via Ollama
│   └── main.py        # FastAPI routes
├── docs/
│   └── sample.txt     # Example document for testing
├── ui.py              # Streamlit frontend
└── requirements.txt
```

---

## Configuration

Settings live in `app/config.py` and can be overridden via a `.env` file:

| Variable | Default | Description |
|---|---|---|
| `LLM_MODEL` | `llama3.1:8b` | Ollama model for generation |
| `EMBED_MODEL` | `nomic-embed-text` | Ollama model for embeddings |
| `CHUNK_SIZE` | `500` | Words per chunk |
| `CHUNK_OVERLAP` | `50` | Overlapping words between chunks |
| `TOP_K` | `3` | Chunks retrieved per query |

---

## Why Local?

- **Zero cost** – no OpenAI/Anthropic billing
- **Full privacy** – documents never leave your machine
- **Works offline** – no internet after initial model download
- **Swappable models** – change `LLM_MODEL` to try different LLMs instantly
