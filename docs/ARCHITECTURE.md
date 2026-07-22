# Loreo — Architecture & Decisions

Living document. Every entry records the decision **and the trade-off**, so the
reasoning survives. (Also doubles as interview prep for the author.)

## Components

| Component | Tech | Why |
|---|---|---|
| Widget | Vanilla JS, Shadow DOM | Zero framework → tiny bundle, works on any host site (WordPress, Next.js, static HTML). Shadow DOM isolates styles both ways. |
| Server | Python + FastAPI | Native SSE streaming, Pydantic validation at the boundary, the lingua franca of the AI ecosystem. |
| Vector + relational store | Postgres + pgvector | One database for chunks, sites, personas, and vectors. Inspectable with plain SQL. Self-hosters get one container, not three services. Trade-off vs. dedicated vector DBs (Pinecone/Qdrant): worse at 10M+ vectors — irrelevant at site scale (thousands of chunks). |
| Keyword search | Postgres full-text (tsvector) blended with vector scores | Hybrid retrieval: embeddings catch meaning, keywords catch exact names/terms. Blend weight is tunable per site, validated by the eval harness (M6). |
| Model layer | LiteLLM router | One interface → OpenAI, Anthropic, Gemini, Groq, Mistral, **and local Ollama**. This is what makes "bring your own key OR fully local" a config choice instead of a code fork. |
| Embeddings | Pluggable: provider API or local `sentence-transformers` | Local mode must not require any external API. Trade-off: local models are weaker than `text-embedding-3-small` — acceptable; eval harness quantifies the gap per site. |
| Admin UI | Server-rendered FastAPI + HTMX (v1) | One process, no second build system for self-hosters. Trade-off: less slick than a React SPA — revisit only if the UI outgrows forms-and-tables. |

## Core flows

### Ingestion (per site)
```
sitemap.xml → fetch pages → strip boilerplate → sentence-aware chunking
  → chunk records carry {site_id, url, page_title, sentence_offsets}
  → image chunks from <img alt>/<figcaption> + surrounding paragraph (M6.5)
  → embed → pgvector
```
Sentence offsets are stored **at ingest time** — that's what makes exact-quote
citations cheap at query time.

### Answering
```
question + current page path
  → hybrid retrieval (vector + keyword), same-page chunks boosted
  → confidence gate: below threshold → honest fallback + contact handoff
  → persona prompt (per-site tone) + numbered context blocks
  → LLM (LiteLLM route per site config) → SSE stream
  → answer sentences mapped back to best source sentences
  → citations: [{quote, url#:~:text=fragment, title, image?}]
```

### Citations — the differentiator
Not "source: /about". Each claim links via **URL text fragments**
(`/about#:~:text=founded%20in%201962`) so the browser opens the page scrolled
to the exact sentence, highlighted. Mapping = embedding similarity between each
answer sentence and the retrieved chunks' sentences (offsets stored at ingest).

## Multi-tenancy

One deployment serves many sites. `sites` table keyed by `site_id`:
persona (name, avatar, greeting, tone prompt, fallback), theme, model profile,
crawl settings. The widget passes `data-site`; every retrieval query filters by it.
Same principle as enterprise multi-tenant SaaS, in miniature.

## Secrets policy (day one, non-negotiable)

1. Nothing secret is ever committed. `.env` is gitignored; `.env.example` documents shape.
2. **UI-first key management (M5):** provider keys are entered on the admin
   "Model Providers" page, validated server-side with a test call before saving,
   and encrypted at rest with **Fernet**. Precedence: UI-stored key > env var —
   env support stays for Docker-secrets/CI deployers.
3. **Exactly one bootstrap secret lives in the environment:** `LOREO_MASTER_KEY`,
   which decrypts the stored keys. It can never live in the DB it protects.
4. **Write-only fields:** once saved, a key is never displayed again — only a
   fingerprint (`sk-...x4F2`) and created-date. Editing = replacing.
5. Keys never travel toward the browser after save: `/config/{site_id}` (what the
   widget fetches) must never contain provider config. Redact keys in all logs.
6. Fully-local mode (Ollama + local embeddings) requires zero keys.
7. V2 (documented, not built): pluggable external secret managers
   (Vault, AWS/GCP Secret Manager) for enterprise deployments.

## Deliberately NOT in v1

Auth for the admin UI beyond a single shared token, billing, analytics dashboards,
JS-rendered-site crawling (Playwright), vision-model image captioning, LangChain.
Scope discipline is a feature. V2 rebuilds orchestration on LangGraph — after the
raw version exists and its pain points are personally understood.
