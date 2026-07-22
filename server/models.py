"""Model layer: one interface, any provider or local Ollama.

Wraps LiteLLM: per-site model_profile -> provider + model + key. Keys come
from env or (later) admin-UI-entered values decrypted with LOREO_MASTER_KEY.
Embeddings are pluggable too: provider API or local sentence-transformers.

M3 (minimal: one provider from env) -> M5 (profiles + encrypted keys): TODO(you)
"""

# TODO(you): M3 minimal, M5 full
