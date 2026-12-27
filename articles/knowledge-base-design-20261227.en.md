# From measurement to change: a complete methodology for upgrading a personal knowledge base (Dec 2026)

> Subject: a personal knowledge base of ~184k chunks / ~16.8k documents (Markdown index + FAISS + BM25).
> This is a full upgrade cycle: baseline survey → external evidence → controlled experiments → staged implementation → eval & weekly loop. Every number comes from a rerunnable script; negative results and "what we chose not to do" are published too.

## One line
KB answer quality ≈ retrieval recall × time semantics × chunk granularity. **Measure first** — an eval without gold gives you MRR=1.000 illusions (we actually saw one).

## 1. The methodology: a six-step loop

| Step | What | Output |
|---|---|---|
| 1 Define | Split "quality" into coverage / accuracy / time — never mix them | three measurable axes |
| 2 Survey | Read-only DB: scale, models, fields, filter logic | a table with numbers |
| 3 Evidence | Only first-hand, checkable sources; authors who publish negatives | accepted/rejected ledger |
| 4 Experiment | Write the criterion first, run the control; log failures | experiment table incl. negatives |
| 5 Implement | Additive, reversible, shadow, verify each step | small commits + tests |
| 6 Close the loop | Gold regression + weekly DB report | a stable baseline |

**Two iron rules**: ① an eval without gold is not an eval (our old "any hit in top 5" eval was forever MRR=1.000); ② no change ships if it misses the pre-registered criterion.

## 2. Baseline survey (measured)

| Metric | Value |
|---|---|
| chunks / docs | 184,602 / ~16.8k active |
| embedding models in one index | unknown-legacy 107,819 (58.4%) + qwen3.7-text-embedding 76,665 |
| chunk shapes | v2-semantic 76,783 / paragraph 76,482 / conversation_sketch 4,371 / other 344 |
| time fields | `source_date_hint` empty; `freshness` filter reads `ingested_at`→`source_mtime` (file time, not content time) |
| retrieval config | 50 candidates per path, RRF k=60, qwen3 rerank, per_doc_max=2 (after rerank) |
| old eval | 80 questions, "any result in top 5" → MRR=1.000 (**no gold, a fake metric**) |
| images | 1,727 md with images; 4,101 empty-alt refs (342 docs); local image files = 0 |

## 3. External evidence (acceptance rule: checkable + publishes negatives)
- gbrain (34.7k stars): admits shipped 100k is 69.4% (prototype 94.4%), 100% of history-dependent misses are retrieval-side, `--until` leaks supersession edges → **leaderboard numbers are not your gains**.
- Chroma chunking benchmark: 200-token recursive splitting is most stable; 800-token default is the worst; semantic chunking costs more than it gives (arXiv 2410.13070 agrees).
- Anthropic Contextual Retrieval: 49% (67% with rerank) is a vendor self-report → borrow the idea, measure the gain yourself.
- Vendor-reported memory-framework benchmarks: not accepted.

## 4. Experiment log (all rerunnable)

| # | Question | Method / n | Result | Decision |
|---|---|---|---|---|
| E0 | Retrieval baseline | sandbox 473 valid (doc-level) | R@5: dense .7146 / BM25 .6829 / hybrid .7421 / hybrid+per-doc2 .7505 | keep hybrid + quota |
| E1 | Production gold baseline | prod index, 473 q | R@5 .4651 / R@1 .3150 / MRR .3723 / nDCG .3955; by type: image .5650 / plain .4381 / voice .3256 | first usable yardstick |
| E2 | Can a free intranet 8B replace it? | intranet Qwen3-Embedding-8B 4096 vs current 1024, 473 q | R@5 .6554 vs .7146 (**−5.92pp**); same model at 1024: .6342 | free ≠ better; **no** |
| E3 | Re-embed the 58.4% legacy? | 100 legacy-only docs / 1,649 chunks | cos(legacy, qwen3.7)=0.998 (98.6% > .999); 68 valid q: both R@5 .8824 | it was a **label not backfilled**, not two spaces → saved ~¥22; **no** |
| E4a | Per-doc pre-cap (no rerank) | sandbox 473 | R@5 .7442 → cap3 .7484 → cap2 **.7526 (+0.84pp)** | candidate |
| E4b | Same **with rerank** (A2) | qwen3-rerank top 50, 471 ok | base R@5 .8365 / pre2 .8365 / pre3 .8365; MRR .7466/.7465/.7475 | gain disappears → **cancelled** |
| E5 | Strict temporal (A1) | 30 same-family "as of D" questions (prompt gives only the cutoff) | baseline R@5 .8667, **30% of top-5 contain post-cutoff docs**; as-of filter **.9333**, leak **0%** | as-of works (n=30, directional) |
| E6 | Can date filter be default? | 473 q, off vs filter | both R@5 .4651 / R@1 .315; only 4 future-dated chunks in DB | default on, **no regression** |
| E7 | Whole-document return for conversations | voice, 86 q; same-budget comparison | R@1 .3605 / R@3 .5349 / R@5 .6395; 30k-char budget: 3 chunks .5349 vs 2 docs .4767 | chunks win → **no** |
| E8 | Image alt audit | 1,727 md with images | 4,101 empty-alt refs: **local missing 2,814 / http 1,117 / empty link 170 / local exists 0** | see §7: cost-benefit → skip this round |

## 5. Engineering (checkable)
- **Content dates**: `effective_date/effective_date_source` backfilled for 184,602 rows (filename 104,728 / text_head 24,722 / empty 54,664 / frontmatter 488); both pipeline and vault_sync INSERTs write them; unknown stays empty — **never fall back to mtime**.
- **Pool diagnostics**: search returns `pool{recall_n,dense_n,bm25_n,fused_n,distinct_docs,max_same_doc,saturated}` + `rerank_skipped/rerank_failed`; one real query: `max_same_doc=14`.
- **Gold eval protocol**: `eval_protocol_v2.py` (--gold; Recall@1/5/10, MRR@5, nDCG@5, per-type, cost).
- **Supersession + as-of**: `doc_supersession` table + `--as-of` (only edges written on/before DATE) + `kb_supersession_sync.py`; **5/5 unit tests pass**.
- **Chunker hygiene**: `chunker_version`, `embedding_input_hash`; `split_oversize` (new docs above 6,000 estimated tokens are split; **unit test passes**); fixed 73 new rows missing these fields.
- **Date filter default on**: `date_mode=filter` (default; drops effective_date later than as_of/today; undated kept).
- **Loop**: `kb_weekly_report.py` + `kb_supersession_sync.py`, Mondays 09:00 cron (no-agent, local).
- Every step: backup → change → unit test → regression → verify; ~9 files changed (+519/−10).

## 6. Negative results (published)
- Intranet 8B embeddings −5.92pp → no.
- Re-embedding legacy is useless (cos 0.998) → saved ~¥22.
- Per-doc pre-cap gives no gain once rerank is on → cancelled.
- Whole-document return is not better than chunks at the same budget → no.
- "**+0.84pp without rerank** does not survive the production rerank path" — the lesson worth remembering most.

## 7. What we chose not to do: image descriptions (a cost-benefit decision)
- Scale: 4,101 empty-alt refs across 342 docs (~2% of docs); **local missing 2,814, http 1,117, empty link 170, local file exists 0** — the images are not local; md keeps only links.
- To do it: re-fetch images (many will fail) + intranet VLM captions + write back + re-embed + build image-question eval → **~2–3 person-days + ≲¥5**, benefit unknown.
- Meanwhile "image-text" is already our **best** category in production (R@5 .5650 vs plain .4381, voice .3256) → not the bottleneck.
- Decision: **no full image-captioning this round**; if done, start with a 20-doc pilot (refetch → VLM → 20 image questions → measure R@5). A deliberate trade-off, not an omission.

## 8. Limitations
- 473 questions are model-generated single-passage factoids (no conflicts/multi-hop); doc-level; single run without confidence intervals.
- A1 has only 30 questions, no judge review; dates come from filenames (month may be wrong).
- Lossless reassembly only spot-checked at line level; 689 historical oversize chunks are marked only.
- Pool diagnostics are observability only, ranking unchanged; `boost` not implemented.

## 9. Source ledger (what we used / what we did not / why)

**Acceptance rule**: first-hand & checkable > second-hand; **authors who publish their own negative results come first**; vendor-reported benchmark numbers are not accepted unless independently reproducible; **nobody else's number is our gain**.

| Source | What it says | What we used | What we did not use, and why |
|---|---|---|---|
| gbrain repo (README, docs/architecture/RETRIEVAL.md, docs/guides/time-aware-recall.md, src/core/effective-date.ts, src/core/chunkers/recursive.ts, docs/eval-bench.md) | shipped 100k 69.4% (prototype 94.4%); 100% of history-dependent misses are retrieval-side; `--until` leaks supersession edges | `effective_date` priority chain + `source` label (empty stays empty, no mtime fallback); chunk design (CJK punctuation splits, token cap, lossless reassembly, `embedding_input_hash`); `pool_saturated`; as-of anti-leak unit tests; pre-registration + negative-result discipline | **its accuracy numbers** (not our gains); the Go+Postgres stack (no migration); graph/memory layers (cost, wrong scenario) |
| gbrain-evals (BEAM-10M 68.14% vs 67.78%, cost data) | results under a specific configuration | direction only (evidence that results depend on config) | the scores (different corpus/config, not comparable) |
| Chroma "Evaluating Chunking Strategies" | 200-token recursive split is most stable; 800-token default is worst; semantic chunking helps but costs | direction: structural boundaries + token budget (our chunker hygiene) | no wholesale re-chunking: would re-embed 184k chunks, gain unproven |
| arXiv 2410.13070 "Is Semantic Chunking Worth the Computational Cost?" | fixed token chunks are good enough; semantic chunking is costly | direction: **do not switch to semantic chunking** | not adopted |
| Anthropic Contextual Retrieval (49%, 67% with rerank) | contextual prefixes improve retrieval | concept only | not adopted: vendor self-report; full re-embed is expensive (and our prefix test showed limited gain) |
| Jina Late Chunking | pool after long-context embedding | concept only | not adopted: needs a long-context embedding model we do not have |
| RAPTOR (recursive summary tree) | hierarchical summaries help long-doc QA | concept only | not adopted: tree-building cost, suited to summary queries |
| LongMemEval (arXiv 2410.10813) | five long-term memory abilities incl. temporal reasoning / knowledge updates / abstention | **adopted its dimensions**: we built the 30-question A1 strict temporal set | did not quote its benchmark scores |
| LoCoMo / BEAM | conversation memory benchmarks | background only | no numbers quoted |
| Zep / Graphiti (bi-temporal knowledge graph) | dual time (valid_from/valid_to + recorded) | **borrowed the bi-temporal idea** → `supersedes` / `valid_until` / `--as-of` (only edges written on/before the date) | no framework adoption (cost; built for conversational memory) |
| Mem0 (arXiv 2504.19413, LoCoMo +26%) | memory layer framework | — | **not accepted**: vendor self-report, contested by peers the same month |
| GraphRAG / LightRAG / HippoRAG | graphs help global/multi-hop queries | concept only | not adopted: cost; our queries are mostly factoid |
| Lost in the Middle (arXiv 2307.03172) | U-shaped long-context curve | viewpoint (long context is not the solution) | no change shipped |
| RAGFlow / WeKnora / Dify / QAnything | open-source RAG platforms | feature inventory only | not adopted (not tested one by one) |
| Self-RAG / CRAG | self-reflective / corrective retrieval | concept only | not adopted (cost, needs generation-chain changes) |
| The WeChat article | second-hand summary (~34k stars etc.) | entry point only | its numbers not trusted (repo text wins on conflict) |
| Our earlier VL pilot (200 images × 21 queries, 2026-11-23) | VL direct MRR@5 0.619 < OCR+BM25 0.857; fusion helped a bit (0.726→0.771) | **accepted as a decision input**: no multimodal vector as the main path | — |
| Our own experiments (E0–E8) | see §4 | used | — |

**In one sentence**: from outside we borrow **mechanisms** (date priority, pool diagnostics, bi-temporal, evaluation discipline), never **numbers**; every "not used" has a reason.

## 10. Reusable checklist
1. Build a gold eval first; never trust MRR without gold.
2. Survey first: model distribution, chunk shapes, time fields, filter logic.
3. Accept only checkable evidence; look for authors' negative results.
4. Small sample → pre-registered criterion → then scale.
5. Make every change reversible and verifiable; write reasons for every "we didn't do it".
