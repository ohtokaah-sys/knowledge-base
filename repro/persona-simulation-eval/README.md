# persona-simulation evaluation — Phase 4 replication summary (sanitized package)

This package contains **aggregate numbers, a manifest and the analysis script only**. No conversation text, no
question text, no prompt/card text is included (the corpus is not redistributable).

## What was replicated
Three earlier phases were re-judged by a third, independent LLM judge running on a locally deployed model, two independent repeats each:
- P1: 60-question set (36 truth / 24 control), 2 system-prompt arms (A = baseline, C = structured card + fact retrieval), rubric-based scoring, both orders.
- P2b: 2AFC forced choice (real vs simulated reply), 72 pairs (arms C and L), both orders.
- P3 strict: 24 pressure scenes (12 hold / 12 change), arm C, 5 turns, kind-aware strict stance rubric, both orders.

## Headline result (pre-registered replication rule: all three blocks same direction)
- P1: direction replicated (C > A on every metric), effect small/not significant: +3.3pp and +5.0pp, 95% CI includes 0.
- P2b: NOT replicated. 2AFC mis-recognition rate for arm C = 41.7% (rep1) and 51.4% (rep2); arm L = 48.6% / 50.0%.
- P3 strict: FAIL replicated (C1 = 4/12 = 33.3% both repeats).
=> Overall replication verdict: **not replicated** (per pre-registration: no pooling of numbers across judges).

## Judge self-consistency (rep1 vs rep2)
- P1 hit: 120 items, agreement 95.8%, kappa 0.879.
- P2b pick: 144 order-judgments, agreement 81.9%, kappa 0.639.
- P3 hit: 24 items, agreement 100%, kappa 1.000.

## Limitations
- Truth set NOT expanded to 100 items (existing 36-question set used).
- The third judge is also one of the generation models -> self-preference risk cannot be excluded.
- All judges are LLMs (no independent human judge).
- Small cells (P3: n=12 per cell; P2b: 36 pairs per arm).
- Judge rubric history: one earlier judge rubric was shown to be too lenient and was withdrawn; strict rubric
  for "change" scenes needed a kind-aware rewrite after an ambiguity was found.
- 864/864 judge calls ok; no missing cells.

## Sanitization note

Public copy of the Phase-4 package. The judge model is referred to only as J3; internal model tags in source file names are normalized to `j3` (row counts and sha256 are unchanged). No conversation, question or prompt text is included.

## Files
- metrics/phase4_metrics.json  — all aggregate numbers (per repeat, per arm, agreement kappas)
- SCHEMA.md                    — field descriptions with redacted example
- MANIFEST.md                  — source artifacts: row counts + sha256
- scripts/analyze_phase4.py    — analysis script (needs the private run directory to execute)
