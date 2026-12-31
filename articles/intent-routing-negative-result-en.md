# Intent Routing for a Skill Library: a Negative Result and a Reproducible Evaluation Method

> Chinese source: [intent-routing-negative-result-zh.md](intent-routing-negative-result-zh.md)
> Subject: a single-machine, always-on personal LLM agent (Hermes Agent) with 294 active skills.
> Outcome: **no intent router**. We keep the evaluation assets (golden sets, eval script, one generator fix); the restart condition is a question set with **≥85% agreement between two independent annotators**.
> Number anchor: the figures correspond to knowledge-base commit `725cb7c` (first commit adding this article; local evaluation assets are not publishable, definitions are in the text).

## TL;DR

We wanted to add an "intent → skill" routing layer on top of 294 skills (and later consider multi-skill composition). Before building it, we measured four things: how many tokens the skill index costs per turn, trigger coverage, deterministic prefilter recall, and whether the historical "which skill was actually loaded" can serve as ground truth. All three gates failed:

1. The index injected every turn is 14,735 chars (~3,700–5,300 tokens) with all 294 names already in the prompt — **a router can save at most that much**;
2. A deterministic trigger-substring prefilter reached recall@1 = **3.3%** on real user messages (v1, n=60), **15.4%** on a cleaned, manually confirmed subset (v2, n=26), and **21.1%** on the subset both annotators agreed on (n=19);
3. "Which skill was actually loaded" **is not ground truth**: in a 16-item manual review, wrong+uncertain was 50%; a second reviewer on 30 items agreed only **66.7%**.

Decision A: keep the evaluation assets, ship no router. No sidecar decision fields now (it can be filed separately as index-quality work); no main-model replay either.

---

## 1. Problem statement and ground facts

| Metric | Value |
|---|---|
| Active SKILL.md files | 294 (plus 248 archived; 274 if counted at depth 3) |
| Skill index block in the system prompt (layered) | 14,735 chars / 180 lines / 2,539 CJK chars ≈ 3,684–5,334 tokens |
| For comparison: SOUL text | 8,145 chars ≈ 4,050 tokens (the index is 1.3x larger) |
| Description clipping | each line clipped to 60 chars; **118/294 (40.1%) exceed 60 chars** |
| Trigger coverage | 274/294 (93.2%); 1,466 triggers across 92 domains |
| Machine-readable index | already exists: 294 skills / 1,466 triggers / 92 domains, refreshed daily |
| Vector index | already exists: 16.3 MB (full-text skill embeddings) |
| Frontmatter decision fields (object type / product / needs-confirm / cost / examples) | **0/293** |
| Usage distribution | 322 active records, 19,904 loads; top-20 skills = 53.7%, median 10 loads |

Background: putting every skill name into the prompt every turn is **already done**. So "routing" for us means "replace injection with retrieval/classification", not "find a skill from scratch".

## 2. Community and paper evidence (standard: reproducible, and honest about negatives)

| Source | Date | Number / claim | Relevance to us |
|---|---|---|---|
| ToolLLM (arXiv 2307.16789) | 2023-07-26 | 16,464 APIs over 49 categories; decision-tree search plus training | Retrieval becomes necessary at 10k+ tools; we have 294 |
| Gorilla (2305.15334) | 2023-05-25 | Retriever-aware fine-tuning reduces API hallucination | "Retrieve first" is a route, not proof of payoff |
| ToolkenGPT (2305.11554) | 2023-05-23 | Tool names learned as embedding tokens (toolkens) | Needs a training stack; we have none |
| RouteLLM (2406.18665) / LMSYS blog | 2024-06-27 / 07-01 | Routing between two LLMs: >85% cost cut on MT-Bench, 45% on MMLU, 35% on GSM8K while keeping 95% of GPT-4 quality; the router is a **trained classifier** | The gain comes from a price gap between models; we pick among skills of one model, so the ceiling is ~5k tokens/turn |
| RouterBench (2403.12031) | 2024-03-19 | Routing evaluation framework with >405k inference outcomes | Routing needs an eval framework first — that is what we lacked |
| Small LLMs Are Weak Tool Learners (2401.07324) | 2024-01-14 | Small models struggle when carrying all tool use; multi-agent decomposition helps | A caution against making a small Flash model the decider |
| Voyager (2305.16291) | 2023-05-25 | Skill library: 3.3x unique items, 2.3x travel distance, 15.3x faster tech-tree progress | The library's value is reuse/composition, not "pick one" |
| How Many Tools Should an LLM Agent See? (2605.24660) | 2026-05 | Registries of 20–3,251 tools; on BFCL (370 tools) a learned policy showing **7 tools on average** reaches **90.3%** coverage (50 tools: 90.8%); on ToolBench (3,251 tools) a fixed shortlist of 5 covers **64.7%**, but finds *nothing* on the hard queries where the right tool ranks 6th–20th | Closest match: shortlists improve accuracy but miss tools ranked 6–20 → a prefilter can only be a hint, never replace the full fallback |
| Training Small LMs for Transferable Tool Selection (2610.31483) | 2026-10 | RL post-training: an 8B model beats a 402B model on ToolBench | Counter-evidence: small-model routing *can* work, but with training and data, not a prompt |
| ToolRet (2503.01763) | 2025-03 | Most tool benchmarks pre-label small candidate sets; IR models look better on tool retrieval than they are | Warns against "retrieve then let the LLM pick": if retrieval misses, everything downstream is wrong |
| MDPI Algorithms 2026, 19(6), 447 | 2026-06-01 | More tools, lower selection accuracy | Partly mitigated by our name folding |
| Anthropic Agent Skills | 2025-10-16 | Only name + description metadata is preloaded; bodies are read on demand (progressive disclosure) | Same shape as our 60-char clipping + name folding; the industry picks layered disclosure over a classifier router |
| Anthropic: Code execution with MCP | 2025-11-04 | Tool-definition tokens 150,000 → 2,000 (-98.7%) | Token blow-ups come from tool-definition scale; we are far below it |
| Jev / TypeSafe System One (LangChain 2026-09-17; OpenRouter 2026-09-19) | 2026-09 | A dedicated decision model: state + predefined options (choice/noul/score) → typed answer with probabilities; support-ticket benchmark: $2.5/1000 tickets at 194ms; small LLM $0.09/1000 at 1s; frontier LLM $2.88/1000 at 2s; "it can pick, not write"; limits: text only, reads criteria literally, irrelevant detail in state lowers accuracy | It is genuinely useful — when options are well-defined, decisions are single-step, and wrong picks are cheap. None of those hold for us |

Synthesis: routing pays off when (a) options are few and mutually exclusive, (b) a wrong pick is cheap, (c) volume is high, (d) candidate models have a wide price gap, and (e) trustworthy labels exist. We have 294 overlapping skills, misroutes that skip mandatory gates, a single low-volume user, one model, and zero ground-truth labels. **Intent routing is not overhyped; we are simply outside its applicability set.**

## 3. Experiments: what we did and why

**Why evaluate before building**: we had no golden set at all. Without one, any routing accuracy is an impression; and whether the historical "loaded skill" is reliable had never been checked either.

### R0-a: build golden set v1 and measure the deterministic prefilter (no model calls)

- Design: 140 items = 60 real (user messages from single-skill sessions) + 60 trigger paraphrases + 20 negatives; fixed seed and cutoff, reproducible.
- Results: real 60 items recall@1/@3/@5 = **3.3%** (2/60), coverage 43.3%, 0.62 candidates on average; paraphrase 100% (by construction, not evidence of efficacy); negatives abstained 20/20; all 140 items scored in 7.5 ms.
- Takeaway: the trigger-substring prefilter has almost no recall on real messages.

### R0-b: independent manual review + data defects

- 16 real items (head and tail of the usage distribution), judged by intent only (ignoring history): correct 8 / wrong 5 / uncertain 3; wrong+uncertain = **50% > 20% stop line** → stop.
- Same batch exposed v1 defects: of the 60 "real" items, 10 were worker prompts, 2 gateway JSON, 1 cron output, 4 subagent messages (17/60 not user messages); 11 of the 20 "negatives" were worker prompts → the 20/20 abstention number did not mean anything.
- Also found: 6 skills whose description in the index was literally `>-` (root cause below).

### R0-c: cleaning, v2 subset, generator fix

- Cleaning: 2,761 user messages in the window → 912 auto/agent dropped → 1,849 kept; 384 single-skill sessions; 510 labelable items; 107 negative candidates.
- v2: 47 items = 37 real (manually judged: 26 correct / 7 wrong / 4 uncertain, 28 skills) + 10 negatives (probes and single-step commands). Curated for judgeability, not traffic-weighted.
- v2 prefilter: on the 26 correct items → coverage 38.5%, recall@1/@3/@5 = **15.4%** (4/26); negatives abstained 10/10.
- Root cause of `>-`: the frontmatter uses a valid YAML folded block (`description: >-` with indented body), while the index generator captured `description` with a single-line regex and stored `>-`. The system prompt itself parses YAML and was always fine. We fixed the **generator** minimally (block-scalar support) and regenerated: 294 skills / 92 domains / 1,466 triggers, 0 bad descriptions. No SKILL.md was touched.

### R0-d: second reviewer + final verdict

- A separate read-only subagent reviewed 30 items (my 26 correct + 4 uncertain): **agreement 20/30 = 66.7%, disagreement 33.3% > 20%**.
- Of my 26 correct: reviewer said 19 correct / 4 wrong / 3 uncertain; of my 4 uncertain: 1 correct / 2 wrong / 1 uncertain. Only **19 items** were agreed correct by both.
- The 7 wrong items got a `true_skill` from the reviewer; the prefilter hit 0 of them.
- On the 19 agreed-correct items: coverage 36.8%, recall@1/@3/@5 = **21.1%** (4/19).
- Disagreements cluster in overlapping areas (two "CI" skills, four or five audit-type skills, model-config vs model-tiering) → the criterion itself is unstable, not a single slip.

## 4. Final decision

**Option A: keep the evaluation assets (golden v1/v2, eval script, clean extractor, generator fix, three reports) and do not build a router.**

Three reasons:
1. Labels are unreliable: historical-load labels disagree with independent judgement 50% of the time (n=16); two reviewers agree only 66.7% (n=30) — both fail the 20% disagreement bar.
2. Prefilter recall is low: 3.3% / 15.4% / 21.1% across versions — far from usable.
3. Small upside, large downside: replacing the index saves at most ~5k tokens/turn; a wrong skill pick skips mandatory gates and review steps.

**Restart condition (written down)**: a question set of ≥60 items including negatives and composition cases, with **≥85% agreement between two independent annotators**. Only then consider a small-model selector, and shadow-only (log, never inject) for two weeks first.

## 5. If we ever restart

1. **Options first**: add sidecar decision fields for the top 10–15 skills (object type / product / needs-confirm / cost tier / example utterances / when not to use), merged into the index by the generator; leave the 294 SKILL.md files alone.
2. **Dual-blind labelling**: two annotators label ≥60 items against a written criterion; agreement <85% ends the project.
3. **Two-stage + confidence abstention**: retrieve top-20 candidates with embeddings (the 16.3 MB index already exists), then let an intranet model choose one or `none` among those 20 with a confidence score; feed only the user message as state (a known Jev-class weakness is that irrelevant state detail lowers accuracy).
4. **Gates**: top-1 ≥85%, top-3 ≥95%, negative abstention ≥90%, misroute ≤5%, token cut ≥30%.
5. **Cost estimate (not run)**: a main-model replay over 140 items ≈ ¥1.57 (peak) / ¥0.79 (off-peak); 26 items ≈ ¥0.29; latency unmeasured.

## 6. Lessons

- **Measure before buying**: without a golden set, any "routing accuracy" is an illusion.
- **History is not ground truth**: a skill having been loaded proves someone picked it, not that it was right.
- **Auto messages contaminate samples**: worker prompts, gateway JSON and cron output masquerade as user messages and distort both the data and the conclusion.
- **Description hygiene is the bottleneck**: 60-char clipping leaves 40% of descriptions truncated, 6 were broken by a parsing bug — both cheaper to fix than swapping the selector.
- **Written is not shipped**: the repo already had a Flash routing implementation whose hook registration was commented out and which logged 0 hits — dead code. A mechanism without observability does not exist.

## 7. Limitations and unverified items

- Single machine, single agent, single user; small n (16/30/47/60), wide confidence intervals.
- Labelling was done by one person plus a second context of the same model family, not a cross-vendor heterogeneous review.
- v2 was curated for judgeability, not traffic-weighted random; recall does not represent production traffic.
- The main-model baseline replay was never run (cost is a price-list estimate); latency unmeasured.
- "118/294 descriptions >60 chars" predates the fix; the fix touched only the 6 `>-` cases and the number was not re-measured.

## 8. Source links

- ToolLLM https://arxiv.org/abs/2307.16789 | Gorilla https://arxiv.org/abs/2305.15334 | ToolkenGPT https://arxiv.org/abs/2305.11554 | Voyager https://arxiv.org/abs/2305.16291
- RouteLLM https://arxiv.org/abs/2406.18665 | LMSYS blog https://www.lmsys.org/blog/2024-07-01-routellm/
- RouterBench https://arxiv.org/abs/2403.12031 | Small LLMs Are Weak Tool Learners https://arxiv.org/abs/2401.07324
- How Many Tools Should an LLM Agent See? https://arxiv.org/abs/2605.24660 | Training Small LMs for Transferable Tool Selection https://arxiv.org/abs/2610.31483 | ToolRet https://arxiv.org/abs/2503.01763
- MDPI Algorithms 19(6), 447 https://www.mdpi.com/1999-4893/19/6/447 | Anthropic Code execution with MCP https://www.anthropic.com/research/code-execution-with-mcp
- Jev: LangChain https://www.langchain.com/blog/building-a-harness-with-jev | OpenRouter https://openrouter.ai/blog/tutorials/jev-vs-llm-when-to-use-each/
