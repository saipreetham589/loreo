"""Sentence-aware chunking with offset tracking.

Chunks must remember where their sentences start/end in the source page —
that stored provenance is what makes exact-quote citations cheap at query
time (docs/ARCHITECTURE.md, "Citations").

Experiment here: fixed-size vs paragraph-based vs sentence-window. The eval
harness (M6) will tell you which wins — this file is where most RAG quality
is won or lost.

M2: TODO(you)
"""

# TODO(you): M2
