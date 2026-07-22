# loreo

> **Your site's lore, with receipts.**
> An open-source assistant that answers as your mascot and proves every claim —
> exact-sentence citations highlighted on your own pages. Self-host it, run
> open-source models, or bring your own keys.

Every site has lore: what you do, who you are, the answers buried three clicks deep.
Loreo turns any text-heavy website into a queryable one — docs, blogs, universities,
newsrooms, nonprofits, museums, product sites — with a character in the corner who
knows all of it and never just says "trust me." Every answer quotes the exact
sentence it came from, linked and highlighted on your own page.

**Status: early development.** Follow along — the roadmap is in the issues.

---

## What it will do

```html
<!-- One line on any site: WordPress, Next.js, plain HTML -->
<script src="https://your-host/embed.js" data-site="my-site" async></script>
```

- 🪷 **A mascot, not a gray robot** — each site configures its own persona: name, avatar,
  greeting, tone. A docs site's guide, a newsroom's archivist, a museum's founder,
  your brand character.
- 📖 **Verifiable citations** — answers quote the exact supporting sentence and deep-link
  to it highlighted on the page (browser text fragments), not just "source: /about".
- 🖼️ **Images as answers** — when a page's image matches the question, the answer shows it.
- 🧭 **Page-aware retrieval** — answers from the page the visitor is on first, the whole
  domain second.
- 🔑 **Any model, your keys, or no keys at all** — OpenAI, Anthropic, Gemini, Groq, or a
  fully local stack with Ollama. Your data never has to leave your server.
- 🛠️ **Web admin** — set up sites, personas, crawling, and models from a browser UI.
- 🤝 **Honest fallback** — when it doesn't know, it says so and offers your contact form
  instead of hallucinating.

## Architecture (short version)

```
embed.js (Shadow DOM widget)
   │  question + current page path        SSE stream back
   ▼
FastAPI server ──► retrieval: pgvector (semantic) + BM25 (keyword), page-first boost
   │                    │
   │                    └─► citations: sentence-level provenance → text-fragment links
   ├─► persona: per-site config → system prompt
   ├─► models: LiteLLM router → any provider or local Ollama
   └─► admin UI: sites, personas, crawl runs, model config
        ▼
Postgres + pgvector  (chunks, sites, personas — one DB, self-host friendly)
```

Full decisions and trade-offs: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## Security posture

- No secrets in this repo, ever. Configuration via `.env` (see `.env.example`).
- Provider keys entered through the admin UI are encrypted at rest (Fernet) with a
  master key that only lives in your environment.
- Self-hosting means visitor conversations stay on your infrastructure.

## Quickstart (target — not all wired up yet)

```bash
git clone https://github.com/saipreetham589/loreo && cd loreo
cp .env.example .env        # add keys, or leave empty for local-only Ollama mode
docker compose up -d        # postgres + pgvector (+ optional ollama profile)
uv sync && uv run python -m server.main
```

## Roadmap

- [ ] **M1** — embeddings playground (understand the foundation)
- [ ] **M2** — crawler: sitemap → clean text → sentence-aware chunks → pgvector
- [ ] **M3** — retrieval API: hybrid search, page-first boost, sentence-level citations, SSE
- [ ] **M4** — embed.js widget: Shadow DOM, streaming, citation links
- [ ] **M5** — persona layer + web admin for site/model config
- [ ] **M6** — eval harness: per-site Q/A suites, scores in this README
- [ ] **M6.5** — image chunks (alt text + captions at ingest)
- [ ] **V2** — orchestration rebuilt on LangGraph (classify → retrieve → answer or hand off)

## License

[MIT](LICENSE)
