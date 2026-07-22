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
2. Keys entered via the admin UI are encrypted at rest with **Fernet**; the master
   key (`LOREO_MASTER_KEY`) exists only in the environment.
3. Fully-local mode (Ollama + local embeddings) requires zero keys.
4. The widget never sees any key — it only talks to this server.

## Deliberately NOT in v1

Auth for the admin UI beyond a single shared token, billing, analytics dashboards,
JS-rendered-site crawling (Playwright), vision-model image captioning, LangChain.
Scope discipline is a feature. V2 rebuilds orchestration on LangGraph — after the
raw version exists and its pain points are personally understood.
