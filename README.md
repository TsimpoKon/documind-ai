# DocuMind AI

[![CI](https://github.com/TsimpoKon/documind-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/TsimpoKon/documind-ai/actions/workflows/ci.yml)

A private PDF question-answering workspace using React, TypeScript, FastAPI, PostgreSQL and pgvector.

## Application preview

![DocuMind AI dashboard](dashboard%20%282%29.png)

Screenshot captured during the offline Playwright document question-answering workflow.

## Features
- Account registration and JWT authentication
- Private document library, PDF upload and deletion
- Page-aware overlapping text chunks and vector retrieval
- Optional OpenAI embeddings and grounded answer generation
- Offline extractive demo with deterministic word-hash vectors
- Chat-style interface with expandable page references

## Architecture
React/Vite → Nginx → FastAPI → PyMuPDF extraction → embeddings → PostgreSQL/pgvector cosine retrieval → extractive or OpenAI answer.

## Local setup
Copy .env.example to .env, set a random alphanumeric database password and random JWT secret of at least 32 characters, then run:

```sh
docker compose up --build
```

Open http://localhost:8080, register and upload a text-based PDF. Offline mode is the default and needs no API key.

For optional AI mode set AI_MODE=openai and OPENAI_API_KEY in .env (never commit secrets). The configured embedding model is text-embedding-3-small and the default answer model is gpt-4o-mini. API usage may incur charges. Uploaded text is sent to the provider for embedding, and questions and retrieved excerpts for generation. Use a fresh database volume or re-upload all documents when changing embedding modes; the vector spaces are incompatible.

## Testing
GitHub Actions runs Pytest, Vitest, TypeScript build, Docker integration, real pgvector retrieval, cross-account isolation and a Playwright PDF upload/question/citation test. Browser screenshots are uploaded as artifacts. CI uses offline mode; results are pending verification.

## Scope and limitations
Portfolio MVP, not production-ready. PDFs must contain selectable text, be unencrypted, at most 10 MB and 100 pages. Original PDFs are not retained; extracted text and vectors are stored. Offline retrieval is lexical, not neural semantic search. Chat history is session-only. AI answers can be incorrect and citations should be checked. Live OpenAI requests have not been verified. Production deployment requires HTTPS, stronger quotas, isolated PDF processing, versioned migrations and security review.
