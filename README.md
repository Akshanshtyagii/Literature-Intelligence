# Literature Intelligence (Production Deployment)

Track, index, and semantically search scientific papers from PubMed and bioRxiv for specific targets/compounds/therapeutic areas.

This repository contains:
- **Original Streamlit app**: `app.py`
- **Production backend inference service**: FastAPI in [`backend/`](backend/)
- **React frontend UI**: Vite + React in [`frontend/`](frontend/)

## Overview

### Backend (FastAPI)
- Loads the embedding model and ChromaDB collections once at startup.
- Exposes JSON endpoints for inference (`/api/v1/predict`) and indexing (`/api/v1/index`).
- Structured logging (request start/end, latency, errors with stack traces).
- Health check endpoint (`/api/v1/health`) suitable for load balancers/monitoring.

### Frontend (React)
- Semantic search UI with source filter, result cards, and abstract expand/collapse.
- Fetch & index UI to ingest papers into ChromaDB.
- Search history stored in `localStorage`.
- Health badge polling `/api/v1/health`.

## API

### `POST /api/v1/predict`
Semantic search against the embedded abstracts stored in ChromaDB.

**Request**
```json
{
  "query": "resistance mechanisms to EGFR inhibitors",
  "n_results": 10,
  "source_filter": "pubmed"
}
```

**Response**
```json
{
  "results": [
    {
      "paper_id": "12345678",
      "title": "Example title",
      "abstract": "Example abstract ...",
      "publication_date": "2024-01-01",
      "source": "pubmed",
      "query_tag": "resistance mechanisms to EGFR inhibitors",
      "authors": ["A Author", "B Author"],
      "keywords": ["Keyword1"],
      "similarity_score": 0.8123
    }
  ]
}
```

### `POST /api/v1/index`
Fetch papers from PubMed/bioRxiv and index them (embeddings + ChromaDB persistence).

**Request**
```json
{
  "query": "CAR-T cell therapy leukemia",
  "sources": ["pubmed", "biorxiv"],
  "max_results": 100,
  "days_back": 90
}
```

**Response**
```json
{
  "total_fetched": 42,
  "newly_added": 39,
  "already_existed": 3
}
```

### `GET /api/v1/health`
Returns service status, model load status, DB connectivity, and uptime. If degraded, returns **HTTP 503**.

**Response**
```json
{
  "service": "ok",
  "model_loaded": true,
  "db_connected": true,
  "total_papers": 120,
  "by_source": { "pubmed": 100, "biorxiv": 20 },
  "uptime_seconds": 123.4,
  "version": "v1",
  "timestamp": "2026-02-23T10:20:30.123456"
}
```

## Environment Variables

Copy the example file and edit it:
```bash
cp .env.example .env
```

Backend env vars used:
- **`PUBMED_EMAIL`**: 
- **`PUBMED_API_KEY`**: Optional (higher PubMed rate limits)
- **`VERIFY_SSL`**: `true|false` (use `false` behind certain corp proxies)
- **`CHROMA_PERSIST_DIR`**: Where ChromaDB persists (default `./chroma_db`)
- **`EMBEDDING_MODEL`**: sentence-transformers model name (default is BioBERT)
- **`ALLOWED_ORIGINS`**: Comma-separated CORS allowlist (default `*`)

Frontend env vars:
- **`API_BASE_URL`** (Docker runtime): e.g. `http://<vm-ip>:8000`
- **`VITE_API_BASE_URL`** (build-time, optional): if you don’t use `API_BASE_URL` injection

## Run Locally (without Docker)

### Backend
From repo root:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Open:
- API docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/api/v1/health`

### Frontend
From repo root:
```bash
cd frontend
npm install
npm run dev
```

Open: `http://localhost:5173`

Dev mode proxies:
- `/api`, `/docs`, `/openapi.json` → `http://localhost:8000`

## Docker (Production-ready)

### Build images
From repo root:
```bash
docker build -t litintel-backend:latest -f backend/Dockerfile .
docker build -t litintel-frontend:latest -f frontend/Dockerfile .
```

### Run containers
Backend:
```bash
docker run -d --name litintel-backend \
  -p 8000:8000 \
  --env-file .env \
  litintel-backend:latest
```

Frontend (runtime-injected API URL):
```bash
docker run -d --name litintel-frontend \
  -p 3000:8080 \
  -e API_BASE_URL="http://localhost:8000" \
  litintel-frontend:latest
```

Open: `http://localhost:3000`

### Docker Compose (recommended)
```bash
docker compose up -d --build
```

## Logging

Backend logs are emitted to stdout (container-friendly) and include:
- Request start/end
- HTTP method/path
- Response status code
- Inference/indexing latency (ms)
- Errors with full stack traces
- A generated **request_id** returned as `X-Request-ID`

Sensitive request/response bodies are not logged.

