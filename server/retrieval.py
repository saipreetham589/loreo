"""Hybrid retrieval with page-first boosting and sentence-level provenance.

The heart of Loreo. Design (see docs/ARCHITECTURE.md):
  1. Vector search (pgvector cosine) filtered by site_id.
  2. Keyword search (Postgres tsvector) on the same chunks.
  3. Blend scores (tunable weight), boost chunks whose url == current page.
  4. Confidence gate: below threshold -> caller should trigger honest fallback.
  5. Return chunks WITH sentence offsets so citations can quote exact sentences.

M3: TODO(you) — write this by hand. No frameworks. If you can explain every
line here, you can explain hybrid RAG to anyone.
"""

# TODO(you): M3
