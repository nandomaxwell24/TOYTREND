# Toy radar
- `python3 -m radar.build` rebuilds `dist/index.html`; add `--refresh` to recount news.
- `data/brands.py` holds researched facts, each with sources. `data/calls.jsonl` logs every call.
- `python3 -m unittest discover -s tests` runs the tests.

Changed from the plan: Google News replaced Wikipedia (rate-limited) as the momentum
signal, and rights are tracked for EU, UK, USA, Israel and the rest of the world.
