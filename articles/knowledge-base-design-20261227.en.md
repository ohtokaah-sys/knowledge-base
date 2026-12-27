# What an ideal knowledge base looks like — and what we changed (Dec 2026 · updated)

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
1. **Content dates**: added `effective_date/effective_date_source` to 184,529 chunks. Sources: filename 104,658, text head 24,719, empty 54,664, frontmatter 488. Empty stays empty — **no mtime fallback**. Filtering is now the default: `date_mode=filter` drops records whose effective_date is later than as_of/today (undated kept); on 473 gold questions off and filter are equal (R@5 .4651).
2. **Pool diagnostics**: search now returns `pool{... distinct_docs,max_same_doc,saturated}` + `rerank_skipped/rerank_failed`. One real query: max_same_doc=14 (14 chunks from one doc in top 50).
3. **Evaluation**: found the old 80-query eval's MRR=1.0 was an artifact (it only checked "any result in top 5", no gold). New gold-based script on 473 questions, production index: R@1 .315 / R@5 .465 / MRR .372 / nDCG .396; by type R@5: image-text .565 / plain .438 / voice .326.
4. **Supersession, minimal**: `supersedes:`/`valid_until:` frontmatter + `doc_supersession` table + `--as-of`; as-of only sees edges written on or before the date (anti-leak). 5/5 unit tests pass. No frontmatter in today's docs → zero effect on current data.
5. **Chunker hygiene**: `chunker_version`, `embedding_input_hash`; estimated-token soft limit 6,000 (0.37% above); new documents are split at ~6,000 estimated tokens before embedding (`split_oversize`, unit test passes), historical chunks stay marked only; 5 longest docs 100% line-level coverage.
6. **P2 skipped**: multimodal embedding — pilot (200 images × 21 queries) VL direct MRR@5 0.619 < OCR+BM25 0.857.

## Three follow-up experiments (same 473-question sandbox)
- **Before = after**: old and new search returned identical `faiss_index` lists on 3 queries (3/3) → P0/P1 do not change ranking; zero gain is structural.
- **Per-doc quota moved earlier** (offline simulation, no rerank): unlimited R@5 .7442 → cap 3 .7484 → **cap 2 .7526 (+0.84pp)**, R@10 +1.27pp. **Not confirmed with rerank — see A2.**
- **Temporal questions (79, date in query)**: hybrid R@5 .7089 → with `effective_date` month filter **.7595 (+5.06pp)**, R@1 .5823→.6456. **Limits**: the question already states the month, only 80 docs / 826 chunks, date from filename, no judge review — not a production forecast.
- **Whole-document return (observation)**: voice category hybrid R@1 .3605 vs R@5 .6395 (n=86) → returning only the top-1 full document hits .36, below .64 for 5 chunks; whole-doc return needs more recall windows.

## Gate experiments A1/A2 (added 2026-12-27; intranet generation, production embedder)
- **A1 strict temporal** (30 same-family "as of D" questions; the prompt gives only the cutoff, not the answer date): baseline R@5 .8667 / R@1 .7667, and **30.0% of queries had a post-cutoff document in top 5**; with the `effective_date <= D` as-of filter: **R@5 .9333 / R@1 .8000, leakage 0%**. Small sample (30), directional only.
- **A2 per-doc cap with rerank** (473 valid, 471 ok, qwen3-rerank top 50): base R@5 .8365 / MRR .7466; pre-cap2 .8365 / .7465; pre-cap3 .8365 / .7475 → **the +0.84pp from the no-rerank simulation disappears once rerank is on** → do not pre-cap; keep the post-rank `per_doc_max=2`.
- Cost: two A2 rerank runs ≈ 17.6M tokens ≈ ¥8.8 (estimate; includes one rerun after a script bug).

## Negative results (worth as much)
- A free intranet Qwen3-Embedding-8B (4096-d) scored **−5.92pp R@5** vs our current 1024-d model on 473 questions → free ≠ better.
- **"Re-embed legacy" rejected by measurement**: 100 legacy-only docs (1,649 chunks), cos(legacy, new)=0.998 (98.6% > 0.999); 68 valid questions gave identical R@5 (0.8824). "58.4% legacy vectors" was a **label not backfilled**, not a second vector space → saved ~¥22.
- gbrain's shipped 100k score is 69.4% (prototype 94.4%); 100% of history-dependent misses were retrieval-side; `--until` leaked post-cutoff supersession edges → leaderboard numbers ≠ your gains.
- Semantic chunking (Chroma benchmark, arXiv 2410.13070): fixed token chunks are already good; semantic chunking costs more, gains little.

## Cost
- First upgrade: < ¥0.01 external (13,217 tokens for 473 query embeddings); rest on a free intranet.
- Follow-up experiments: query embeddings ~15k tokens ≈ ¥0.008; question generation on intranet models.
- Rejected full re-embed: ~¥45.

## Next / open
- Strict temporal eval (no date in query) and rerank-path per-doc cap validation not yet run.
- Weekly: `kb_weekly_report.py` and `kb_supersession_sync.py` run Mondays 09:00 (cron, no-agent, local)
- 473 questions are model-generated single-passage factoids — no temporal/conflict/multi-hop; doc-level; single run without confidence intervals.
- Lossless only spot-checked at line level; the token limit is now enforced for new documents (`split_oversize`), historical chunks untouched.
- Pool diagnostics are observability only, they do not change ranking.
