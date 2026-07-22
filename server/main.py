"""Loreo server entry point.

Owns: FastAPI app, /chat (SSE), /config/{site_id}, /embed.js static, admin mount.

M3: TODO(you) — build this after the crawler works. Suggested route list:
    POST /chat            {site_id, question, page_path} -> SSE stream + citations
    GET  /config/{site_id} -> persona + theme for the widget (public, no secrets)
"""

# TODO(you): M3 — FastAPI app, SSE streaming response, CORS for widget origins.
