# What an ideal knowledge base looks like — and what we changed (Dec 2026)

## One line
KB answer quality ≈ retrieval recall × time semantics × chunk granularity. Miss one and no model can save you.

## The ideal: seven layers with checkable invariants
- **L0 ingest**: provenance, ingest time, **content date (leave it empty when unknown — never fake it with mtime)**, content hash
- **L1 parse**: images → OCR + caption text; audio → timestamped transcript; tables keep structure
- **L2 chunk**: structural boundaries + token budget; version and input hash per chunk; lossless reassembly testable
- **L3 index**: BM25 + dense; one embedding model per index; VL vectors only as a second signal
- **L4 retrieve**: hybrid recall → per-doc quota → rerank → budget; emit `pool_saturated`; stamp rerank failures
- **L5 memory & time**: effective_date + source; supersedes/valid_until; as-of queries; anchor relative time
- **L6 eval**: pre-registration, holdout, deterministic judging, negative-results ledger; Recall@5, nDCG@5, cost per correct answer

## What we changed (additive only — no vectors touched)
1. **Content dates**: added `effective_date/effective_date_source` to 184,529 chunks. Sources: filename 104,658, text head 24,719, empty 54,664, frontmatter 488. Empty stays empty — **no mtime fallback**.
2. **Pool diagnostics**: search now returns `pool{... distinct_docs,max_same_doc,saturated}` + `rerank_skipped/rerank_failed`. One real query: max_same_doc=14 (14 chunks from one doc in top 50).
3. **Evaluation**: found the old 80-query eval's MRR=1.0 was an artifact (it only checked "any result in top 5", no gold). New gold-based script on 473 questions, production index: R@1 .315 / R@5 .465 / MRR .372 / nDCG .396; by type R@5: image-text .565 / plain .438 / voice .326.
4. **Supersession, minimal**: `supersedes:`/`valid_until:` frontmatter + `doc_supersession` table + `--as-of`; as-of only sees edges written on or before the date (anti-leak). 5/5 unit tests pass. No frontmatter in today's docs → zero effect on current data.
5. **Chunker hygiene**: `chunker_version`, `embedding_input_hash`; estimated-token soft limit 6,000 (0.37% above); 5 longest docs 100% line-level coverage.
6. **P2 skipped**: multimodal embedding — pilot (200 images × 21 queries) VL direct MRR@5 0.619 < OCR+BM25 0.857.

## Negative results (worth as much)
- A free intranet Qwen3-Embedding-8B (4096-d) scored **−5.92pp R@5** vs our current 1024-d model on 473 questions → free ≠ better.
- **"Re-embed legacy" rejected by measurement**: 100 legacy-only docs (1,649 chunks), cos(legacy, new)=0.998 (98.6% > 0.999); 68 valid questions gave identical R@5 (0.8824). "58.4% legacy vectors" was a **label not backfilled**, not a second vector space → saved ~¥22.
- gbrain's shipped 100k score is 69.4% (prototype 94.4%); 100% of history-dependent misses were retrieval-side; `--until` leaked post-cutoff supersession edges → leaderboard numbers ≠ your gains.
- Semantic chunking (Chroma benchmark, arXiv 2410.13070): fixed token chunks are already good; semantic chunking costs more, gains little.

## Cost
- This upgrade: < ¥0.01 external (13,217 tokens for 473 query embeddings); rest on a free intranet.
- Rejected full re-embed: ~¥45.

## Limits
- 473 questions are model-generated single-passage factoids — no temporal/conflict/multi-hop; doc-level; single run without confidence intervals.
- Lossless only spot-checked at line level; token limit measured, not enforced.
- Pool diagnostics are observability only, they do not change ranking.
