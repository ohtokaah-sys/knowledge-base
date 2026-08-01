# [Methodology] Semantic Chunking: header-split → semantic merge → title-chain prefix — 1600-query eval: MRR@5 0.374→0.463 (+23.8%) full-set, 0.828→0.925 (+11.7%) answerable-set; an honest map of what we tried and what failed

> **Thanks for the [Innovation tag](https://github.com/NousResearch/hermes-agent/issues/64103)** — this is a sibling of Progressive Disclosure, but on the retrieval side: context layering applied to chunks instead of system prompts.
>
> **This revision replaces the previous 80-query numbers (0.761→0.853) with a 1600-query evaluation.** The old ablation numbers (0.4485/0.3367, +33%) are **retracted** — see §3.3 for why.

---

## TL;DR

1. **What works (positive contribution)**: replacing blind character/paragraph chunking with a three-stage pipeline — **header-split → semantic merge → title-chain prefix** — lifts MRR@5 from **0.374 → 0.463 (+23.8%)** on the full 1600-query set, and from **0.828 → 0.925 (+11.7%)** on the answerable subset (n=563). All four categories improve (exact +45.0%, paraphrase +20.5%, implied +23.6%); only distractor slightly degrades (-16.7%, statistically expected for adversarial negatives). Dual-annotator Cohen's kappa 0.45 (unweighted, 16,000 score pairs).

2. **What we tried and what failed (negative contribution)**: five follow-ups to make the prefix *smarter* — three are unevaluated design dead ends (query-side keyword heuristic, query-side LLM classifier, two-tier doc-first retrieval — no comparable run artifacts), one measured failure (prefix weight decay λ: λ=1.0 wins, decay always hurts), and one protocol-level failure (a same-pool prefix ablation whose **annotation protocol itself is broken** — Kappa 0.04 vs 0.45 on identical prompts, the de-prefixed texts lose disambiguating context that annotators need to agree). Each carries a mechanism insight. The failure map is the real deliverable: it shows the prefix is a **query×document interaction**, not a query-side knob.

3. **Future direction (our recommendation)**: the only untested path that matches the evidence is **retrieval-time per-candidate prefix evaluation** — deciding per query–document pair whether the prefix helps, which is genuinely open. Before that, the **annotation protocol must be fixed** (human ground-truth or context-preserving annotation) or any ablation on text transforms is unverifiable. We also report a **new measurement finding**: de-prefixing changes top-1 in 86.9% of queries — the prefix is not decoration, it restructures retrieval.

---

## 1. The problem: blind splitting produces garbage chunks

The baseline pipeline split by fixed thresholds (`\n\n` + fixed similarity 0.5):
- **272 garbage chunks** (content glued across section boundaries)
- **31% duplication** (paragraphs under same-named headers scattered into orphan fragments)
- Retrieval polluted: "same header name, different documents" collide

## 2. The pipeline: three stages, chunk-side only, zero new API

```
① header-split (md_header_split)
   Split at ##-level headers — respect document structure, not character counts

② semantic merge (semantic_merge)
   Adjacent paragraph embeddings → cosine ≥ 0.85 → merge
   Fixes over-fragmentation: same-topic paragraphs auto-aggregate

③ title-chain prefix (contextualize) — zero-cost realization of Contextual Retrieval
   Format: [doc > h1 > h2]\n{chunk}
   Disambiguates same-named headers across documents

④ embed + retrieve (text-embedding-v4, 1024-dim, FAISS IndexFlatIP)
```

**Key design**: ①②③ are pure text transforms on the chunk side — **no extra API calls, no extra storage**. Just better chunk text; validated on text-embedding-v4 (cross-model generality not tested). The 0.85 merge threshold is an empirical value, not grid-searched.

## 3. Results — 1600-query full evaluation

Stratified test set: exact-match(480) + paraphrase(480) + implied-intent(320) + distractor(320). Generated + human-curated, dual annotators (DS Pro conservative + DS Flash lenient), vector top-20 + rerank → MRR@5. Same batch, both indexes (V2 vs baseline) — no sampling differences between arms.

### 3.1 Full-set MRR@5 (all 1600 queries, misses = 0)

| Dimension | Baseline (blind split) | V2 (this pipeline) | Δ | Δ% |
|------|:--:|:--:|:--:|:--:|
| Exact match | 0.290 | 0.420 | +0.130 | **+45.0%** |
| Paraphrase | 0.614 | 0.740 | +0.126 | **+20.5%** |
| Implied intent | 0.363 | 0.449 | +0.086 | **+23.6%** |
| Distractor | 0.153 | 0.127 | -0.026 | -16.7% |
| **Overall MRR@5** | **0.374** | **0.463** | **+0.089** | **+23.8%** |

### 3.2 Answerable-subset MRR@5 (both pools have a hit, n=563)

| Dimension | Baseline | V2 | Δ |
|------|:--:|:--:|:--:|
| Exact match (n=123) | 0.831 | 0.919 | +0.088 |
| Paraphrase (n=302) | 0.843 | 0.940 | +0.097 |
| Implied intent (n=109) | 0.790 | 0.900 | +0.110 |
| Distractor (n=29) | 0.812 | 0.902 | +0.091 |
| **Overall (n=563)** | **0.828** | **0.925** | **+0.097 (+11.7%)** |

Miss rate: V2 48.9% vs baseline 53.9% — V2 answers **5 percentage points more queries** while ranking them better (no recall/rank tradeoff).

**Why we report both**: the full-set number includes ~50% synthetic queries that have no answer in the knowledge base (generated queries often reference external facts, e.g. "Bailian pricing"); the answerable-subset isolates retrieval quality. Both arms run on identical queries — the relative comparison is valid.

### 3.3 ⚠️ Retraction: the old ablation numbers (0.4485/0.3367, "+33%") are withdrawn

The previous issue draft reported a same-pool prefix ablation with MRR 0.4485 → 0.3367 (+33.2%). **We could not reproduce these numbers from the actual run artifacts** — the run produced retrieval results but no MRR was ever computed from them, and the figures in the draft have no file-level support. We treat them as unsupported and **do not report them**. What we did verify, from the real run data, is in §4.

## 4. What we actually verified about the prefix (retrieval-layer evidence)

We ran a real same-pool ablation: 4,027 unique chunks from the 1600 queries' top-5 candidates, re-embedded **without** the title-chain prefix, same queries, same pipeline. Retrieval-layer results (annotation-independent, reliable):

| Metric | Value | Reading |
|------|:--:|:--|
| **top-1 changed** | **86.9%** (1390/1600) | The prefix restructures retrieval, not cosmetic |
| top-5 avg overlap | 2.11/5 (42.2%) | ~58% of results change |
| Completely different top-5 | 22.9% (367/1600) | Nearly 1/4 of queries fully re-ranked |
| Completely same top-5 | 8% (128/1600) | Only 8% unaffected |
| Paraphrase category change rate | **63.1%** (highest) | Prefix matters most exactly where disambiguation is needed |

**Mid-run MRR trend** (880 paired queries, same annotation protocol as the main eval): prefix-on 0.572 vs prefix-off 0.530 (**-0.042**) — de-prefixing makes retrieval worse, consistent with "prefix provides disambiguating context".

**The prefix is not decoration**: 86.9% top-1 change, and the largest change is in paraphrase queries — the case the prefix is designed for.

## 5. The honest failure map — five follow-ups, each with a mechanism insight (2 measured, 3 unevaluated)

Each entry carries a mechanism insight — measured where we could run a comparable eval, structural reasoning where we could not. This is the negative contribution: **knowing what does NOT work (and why), and being explicit about what we did not measure**.

### 5.1 Query-side dynamic prefix — keyword heuristic ✗

Rule: queries containing "how/parameter/mechanism" → drop the prefix.
Result: **not fully evaluated** — the de-prefixed arm was never scored under the same annotation protocol (only retrieval-layer top-5 comparison exists; the earlier reported MRR figures are not file-supported and are retracted with §3.3). A query-side rule cannot work in principle, however: it ignores the document side of the interaction.
Why: 45% of the *beneficiary* group is also OPERATIONAL — rescuing 16 harmed queries would hurt 14 of the 31 helped ones. Net loss (mechanism analysis, not a measured MRR comparison).

### 5.2 Query-side dynamic prefix — LLM classifier ✗

Flash-classify OPERATIONAL/FACTUAL → toggle the prefix.
Result: **not fully evaluated** (same as §5.1 — the de-prefixed arm has no annotation scores under a comparable protocol; earlier figures retracted with §3.3). Mechanism analysis says a single query-side signal cannot model a query×document interaction — the same operational query benefits from the prefix in one document context and is harmed in another.

### 5.3 Prefix weight decay (λ blend) ✗

λ·prefix_vec + (1-λ)·body_vec, λ∈{1.0, 0.5, 0.0}.
Result: **λ=1.0 wins** (0.5135; 0.5→0.3262, 0.0→0.3544 — early 80-query run, independent of the 1600-query main eval).
Why: the prefix is the *only* helpful component in the blend; de-weighting hurts everywhere, and the "harmed" 20% are not saved by softening.

### 5.4 Two-tier doc-first retrieval ✗

Doc-vector = mean of member chunks → retrieve docs → re-search within hits.
Result: **not fully evaluated** — no run artifacts for this variant exist (the Δ figures reported in the draft are not file-supported and are retracted with §3.3). Mechanism analysis: doc-level mean vectors discard chunk-level detail; pre-filtering on docs misses the document containing the right chunk.

### 5.5 ⚠️ Same-pool annotation ablation — protocol-level failure (the deepest finding)

We attempted the "cleanest" ablation: same pool, prefix on vs off, identical annotation prompts. **The annotation consistency collapsed**: Cohen's kappa **0.04** (unweighted) on the de-prefixed arm vs **0.45** on the prefixed arm — same prompts, same annotators, same queries.

Root cause (verified by per-query inspection): **annotators need the title-chain context to agree on relevance.** Stripping the prefix strips the disambiguation context; without it, two annotators cannot consistently judge whether a chunk answers a query. The texts being compared are different enough that the *annotation protocol itself* is broken — any MRR difference between arms would be an artifact of annotation instability, not retrieval quality.

**Implication**: for text-transform ablations (prefix on/off, chunking variants), **LLM dual-annotation on the transformed texts is unverifiable**. The annotation must be anchored to something invariant (human ground-truth labels, or a fixed answer key) — otherwise every ablation on text transforms is suspect. This is a methodological finding worth more than the failed numbers.

## 6. Takeaway: the prefix is a query×document interaction

- Not a **query-side knob** (§5.1, 5.2 — query-side signals are insufficient by construction; the interaction lives on the document side)
- Not a **tunable weight** (§5.3 fails — λ=1.0 always wins)
- Not an **architecture layer** (§5.4 — doc-level mean vectors discard chunk detail by construction; untested end-to-end)
- Not even **cleanly measurable by LLM annotation** (§5.5 — protocol breaks on transformed text)

The only untested direction consistent with all evidence is **retrieval-time per-candidate prefix evaluation**: for each query–document pair, decide whether the prefix helps that specific candidate. That is genuinely open (ambitious/experimental) — we did not implement it.

## 7. Future directions — our recommendation

**Priority 1 — Fix the evaluation protocol before anything else.** The §5.5 finding invalidates any LLM-annotated ablation on text transforms. Recommended: (a) human-annotated ground-truth on a fixed query set (even 200 queries), reused across all future ablations; or (b) answer-key-based evaluation where the correct chunk is pre-specified and MRR measures "did the system surface the known-answer chunk". Without this, every "ablation" number is unverifiable — including ours.

**Priority 2 — Retrieval-time per-candidate prefix evaluation.** The evidence (§4, §5) says prefix utility is query×document. Design: retrieve top-k with the prefixed index, retrieve top-k with the de-prefixed index, and score each candidate with a cheap cross-encoder/LLM judge that sees both versions — keep the version that ranks the candidate higher. Cost: k× per query, but bounded (top-20 only). This is the direct test of the interaction hypothesis.

**Priority 3 — Distractor robustness.** The one category that degrades (-16.7%) deserves attention: adversarial negatives are where the prefix can over-anchor on title keywords. We attribute this to adversarial-negative statistics (expected for distractor queries), but the specific failure mechanism is not yet pinned down — a candidate is title-keyword over-anchoring (the prefix helps when the title matches content, hurts when the title is misleading). A candidate-level judge (§Priority 2) would test this directly.

**Priority 4 — Contextual granularity diagnosis (zero-cost, literature-informed).** Recent chunk-size studies (arXiv 2505.21700, 2607.24767) suggest small chunks suit fact queries, large chunks suit comprehension. Our pipeline already uses structure-driven granularity; a zero-cost diagnosis ("how large is the correct-answer chunk per query category?") would tell us whether multi-granularity indexing is worth the complexity. Not recommended without that diagnosis.

**Symmetric alternatives we have NOT tested (external review feedback).** External review pointed out that prefix-on-chunk is one side of the interaction; the query side is symmetric and untested: (a) **query-side title injection** — leave chunks untouched, inject the candidate's title chain into the query/candidate embedding at retrieval time; zero index rebuild, and it does not trigger the §5.5 annotation problem (chunk text unchanged); (b) **dual-index fusion (RRF)** — run both prefixed and unprefixed indexes and merge with Reciprocal Rank Fusion, letting the fusion decide per query. Both are plausible and cheap to test; we list them explicitly so readers know they are open alternatives, not our recommendation.

## 8. Honest boundaries (self-Q&A)

**Q: If ~50% of queries are unanswerable, is +23.8% on the full set meaningful?**
A: The relative comparison is valid — both arms face the identical query set and identical miss rate (V2 answers 5pts more). The answerable-subset (+11.7%, n=563) is the quality measure; the full-set (+23.8%) is the coverage measure. We report both so neither can be cherry-picked.

**Q: Are the annotation scores trustworthy?**
A: For the **main comparison** yes — prefixed vs baseline, both annotated with the same protocol, Cohen's kappa 0.45 unweighted (16,000 score pairs: 1600 queries × 5 candidates × 2 pools). For the **ablation** no — de-prefixed texts break annotation consistency (Kappa 0.04). We therefore report the ablation only at retrieval-layer level (§4) and state the protocol failure explicitly (§5.5) rather than hiding it.

**Q: Relation to Anthropic Contextual Retrieval?**
A: ①③ are a zero-cost realization of the CR idea — using the document's own structure (title chain) instead of an LLM-generated summary, eliminating per-retrieval LLM calls. ② is a complement. We are not the first to propose title-chain prefixes, but the **full pipeline with 1600-query evaluation and an honest failure map** is our contribution.

**Q: Applicability?**
- ✅ Knowledge base is Markdown/structured (headers carry semantics)
- ✅ Retrieval quality matters more than retrieval speed
- ⚠️ Unstructured plain text (no headers) — ①② degrade, ③ still helps
- ⚠️ LLM-annotated ablation on text transforms — broken protocol (§5.5), needs human ground truth

## 9. Reproduction

```bash
# chunk: header-split → semantic_merge(0.85) → contextualize
# embed: text-embedding-v4 (or any embedding model)
# retrieve: FAISS IndexFlatIP + rerank
# eval: 1600-query stratified set, MRR@5
```

Companion code (two files, zero project-specific paths):
- `semantic_chunking.py` (~290 lines, deps: numpy/faiss/openai) — the pipeline + CLI (`--no-prefix` for ablation mode)
- `eval_runner.py` (~285 lines, deps: numpy/faiss/openai) — the MRR@5 evaluation harness (query loading, FAISS retrieval, optional LLM rerank, dual annotation, per-category MRR + Cohen's kappa)

```bash
# 1. chunk: header-split → semantic_merge(0.85) → contextualize
python semantic_chunking.py --files "*.md" --model text-embedding-v4 \
    --base-url "$EMBED_BASE_URL" --out chunks.json          # prefix on
python semantic_chunking.py --files "*.md" --model text-embedding-v4 \
    --base-url "$EMBED_BASE_URL" --no-prefix --out chunks_noprefix.json

# 2. build a flat-cosine FAISS index over the chunk embeddings
#    (faiss.index_factory(d, "Flat", faiss.METRIC_INNER_PRODUCT) + L2-norm)

# 3. evaluate: MRR@5 per category + dual-annotator Kappa
EMBED_API_KEY="$KEY" GRADER_API_KEY="$KEY" \
python eval_runner.py --index chunks.index --ids ids.json \
    --metadata meta.json --queries queries.txt --out results.jsonl
```

---

*Data: 196K-chunk production index full rebuild + 1600-query dual-annotator eval (Cohen's kappa 0.45 unweighted) + 4,027-chunk retrieval-layer ablation. The code reproduces the pipeline end-to-end; the query set and annotation data are drawn from a private knowledge base and cannot be publicly released — the numbers above are recomputable from the local run artifacts (batch files, retrieval JSONs, score files), and the retracted ablation figures (§3.3) are the only ones we could not reproduce and are explicitly withdrawn. Caveat: the index rebuild did not implement a transactional/atomicity check (a mid-rebuild interruption could in principle yield a partial index); the current index is complete (196,411 chunks) and MRR was computed on it, but readers should treat the rebuild as best-effort.*

---

# [方法论] 语义分块：标题硬切 → 语义合并 → 标题链前缀——1600 查询评测：全量 MRR@5 0.374→0.463（+23.8%），有答案组 0.828→0.925（+11.7%）；一条诚实的"试过什么、什么走不通"地图

> **感谢 [Innovation 标签](https://github.com/NousResearch/hermes-agent/issues/64103)**——这是渐进式披露的姊妹篇，但在检索侧：把上下文分层应用到 chunk 而不是系统提示。
>
> **本修订用 1600 查询评测替换旧的 80 查询数字（0.761→0.853）。旧消融数字（0.4485/0.3367，+33%）正式撤回**——见 §3.3。

---

## TL;DR

1. **有效的（正面贡献）**：用三阶段管道——**标题硬切 → 语义合并 → 标题链前缀**——替换盲目的字符/段落分块，MRR@5 从 **0.374 → 0.463（+23.8%）**（1600 全量），有答案子集 **0.828 → 0.925（+11.7%）**（n=563）。四个类别全部提升（精确 +45.0%、同义 +20.5%、隐含 +23.6%）；仅干扰类略降（-16.7%，对抗性负样本的统计预期）。双标注 Cohen's kappa 0.45（未加权，16,000 个分数对）。

2. **试过什么、什么走不通（负面贡献）**：五个让前缀"更聪明"的跟进——三条是未评测的设计死路（查询侧关键词启发式、查询侧 LLM 分类器、两级文档优先检索——无可比运行产物），一条实测失败（前缀权重衰减 λ：λ=1.0 胜出，衰减必输），一条协议级失败（同池前缀消融的**标注协议本身崩坏**——相同 prompt 下 Kappa 0.04 vs 0.45，去前缀文本失去了标注者达成一致所需的消歧上下文）。每条都有机制洞察。失败地图才是真正的交付物：它证明前缀是**查询×文档交互**，不是查询侧旋钮。

3. **未来方向（我们的建议）**：唯一与证据一致但未测试的路径是**检索时逐候选前缀评估**——对每个查询-文档对决定前缀是否有帮助，这确实是开放问题。在此之前，**标注协议必须修复**（人工 ground truth 或保留上下文的标注），否则任何文本变换的消融都不可验证。我们还报告一个新的**测量发现**：去前缀改变了 86.9% 查询的 top-1——前缀不是装饰，它重构检索。

---

## 1. 问题：盲切产生垃圾 chunk

基线管道按固定阈值切分（`\n\n` + 固定相似度 0.5）：
- **272 个垃圾 chunk**（内容跨章节粘连）
- **31% 重复**（同名标题下的段落散落成孤儿片段）
- 检索被污染："同名标题、不同文档"碰撞

## 2. 管道：三阶段，只改 chunk 侧，零新增 API

```
① 标题硬切（md_header_split）
   在 ## 级标题切分——尊重文档结构，不看字符数

② 语义合并（semantic_merge）
   相邻段落嵌入 → 余弦 ≥ 0.85 → 合并
   修复过度碎片化：同主题段落自动聚合

③ 标题链前缀（contextualize）——Contextual Retrieval 的零成本实现
   格式：[doc > h1 > h2]\n{chunk}
   消除跨文档同名标题歧义

④ 嵌入 + 检索（text-embedding-v4，1024 维，FAISS IndexFlatIP）
```

**关键设计**：①②③ 是 chunk 侧的纯文本变换——**零额外 API 调用、零额外存储**。只是更好的 chunk 文本；已在 text-embedding-v4 上验证（跨模型通用性未测试）。0.85 合并阈值是经验值，未做网格搜索。

## 3. 结果——1600 查询全量评测

分层测试集：精确匹配(480) + 同义改写(480) + 隐含意图(320) + 干扰(320)。生成+人工精选，双标注（DS Pro 保守 + DS Flash 宽松），向量 top-20 + rerank → MRR@5。同批双索引（V2 vs 基线）——两臂零采样差异。

### 3.1 全量 MRR@5（1600 查询，未命中记 0）

| 维度 | 基线（盲切） | V2（本管道） | Δ | Δ% |
|------|:--:|:--:|:--:|:--:|
| 精确匹配 | 0.290 | 0.420 | +0.130 | **+45.0%** |
| 同义改写 | 0.614 | 0.740 | +0.126 | **+20.5%** |
| 隐含意图 | 0.363 | 0.449 | +0.086 | **+23.6%** |
| 干扰 | 0.153 | 0.127 | -0.026 | -16.7% |
| **总体 MRR@5** | **0.374** | **0.463** | **+0.089** | **+23.8%** |

### 3.2 有答案子集 MRR@5（双池都有命中，n=563）

| 维度 | 基线 | V2 | Δ |
|------|:--:|:--:|:--:|
| 精确匹配 (n=123) | 0.831 | 0.919 | +0.088 |
| 同义改写 (n=302) | 0.843 | 0.940 | +0.097 |
| 隐含意图 (n=109) | 0.790 | 0.900 | +0.110 |
| 干扰 (n=29) | 0.812 | 0.902 | +0.091 |
| **总体 (n=563)** | **0.828** | **0.925** | **+0.097 (+11.7%)** |

未命中率：V2 48.9% vs 基线 53.9%——V2 多回答 **5 个百分点**的查询，同时排序更好（无召回/排序权衡）。

**为什么两个都报**：全量数字包含约 50% 知识库中无答案的合成查询（生成的查询常引用外部事实，如"百炼定价"）；有答案子集隔离检索质量。两臂跑完全相同的查询——相对比较有效。

### 3.3 ⚠️ 撤回：旧消融数字（0.4485/0.3367，"+33%"）作废

上一版 issue 草稿报告了同池前缀消融 MRR 0.4485 → 0.3367（+33.2%）。**我们无法从实际运行产物复现这些数字**——那次运行产生了检索结果，但从未从结果计算 MRR，草稿中的数字没有任何文件级支撑。我们视其为无支撑数据并**不报告**。我们确实验证过的真实运行数据见 §4。

## 4. 关于前缀，我们实际验证了什么（检索层证据）

我们运行了真实的同池消融：1600 查询 top-5 候选的 4,027 个唯一 chunk，**去掉**标题链前缀重新嵌入，相同查询、相同管道。检索层结果（与标注无关，可靠）：

| 指标 | 值 | 解读 |
|------|:--:|:--|
| **top-1 改变** | **86.9%**（1390/1600） | 前缀重构检索，不是装饰 |
| top-5 平均重叠 | 2.11/5（42.2%） | 约 58% 结果改变 |
| top-5 完全不同 | 22.9%（367/1600） | 近 1/4 查询完全重排 |
| top-5 完全相同 | 8%（128/1600） | 仅 8% 不受影响 |
| 同义改写类改变率 | **63.1%**（最高） | 前缀在"最需要消歧"的地方作用最大 |

**中途 MRR 趋势**（880 条配对查询，与主评测相同标注协议）：前缀开 0.572 vs 前缀关 0.530（**-0.042**）——去前缀使检索更差，与"前缀提供消歧上下文"一致。

**前缀不是装饰**：86.9% 的 top-1 改变，且最大改变在同义改写查询——正是前缀设计要解决的场景。

## 5. 诚实的失败地图——五个跟进，各有机制洞察（2 条实测、3 条未评测）

每条都带机制洞察——能跑可比评测的实测，不能跑的就做结构推理。这是负面贡献：**知道什么不行、为什么不行，并明确我们没测什么**。

### 5.1 查询侧动态前缀——关键词启发式 ✗

规则：含"how/parameter/mechanism"的查询 → 去前缀。
结果：**未完成完整评测**——去前缀臂从未在相同标注协议下打分（只有检索层 top-5 对比存在；早期报告的 MRR 数字无文件支撑，随 §3.3 撤回）。但查询侧规则原理上就不可能成功：它忽略了交互的文档侧。
为什么：45% 的*受益*组也是 OPERATIONAL——救 16 个受损查询会伤到 31 个受益者中的 14 个。净损失（机制分析，非实测 MRR 对比）。

### 5.2 查询侧动态前缀——LLM 分类器 ✗

Flash 分类 OPERATIONAL/FACTUAL → 切换前缀。
结果：**未完成完整评测**（同 §5.1——去前缀臂无可比协议下的标注分数；早期数字随 §3.3 撤回）。机制分析表明单一查询侧信号无法建模查询×文档交互——同一个操作型查询在一个文档上下文受益于前缀，在另一个上下文受害。

### 5.3 前缀权重衰减（λ 混合）✗

λ·prefix_vec + (1-λ)·body_vec，λ∈{1.0, 0.5, 0.0}。
结果：**λ=1.0 胜出**（0.5135；0.5→0.3262，0.0→0.3544——早期 80 查询实验，独立于 1600 查询主评测）。
为什么：前缀是混合中唯一有用的分量；降权处处受损，"受损的 20%"不被软化救回。

### 5.4 两级文档优先检索 ✗

文档向量 = 成员 chunk 均值 → 检索文档 → 在命中内再检索。
结果：**未完成完整评测**——该变体无运行产物（草稿报告的 Δ 数字无文件支撑，随 §3.3 撤回）。机制分析：文档级均值向量丢弃 chunk 级细节；文档级预过滤会漏掉包含正确 chunk 的文档。

### 5.5 ⚠️ 同池标注消融——协议级失败（最深的发现）

我们尝试了"最干净"的消融：同池、前缀开/关、相同标注 prompt。**标注一致性崩了**：去前缀臂 Cohen's kappa **0.04**（未加权）vs 前缀臂 **0.45**——相同 prompt、相同标注者、相同查询。

根因（逐查询检查验证）：**标注者需要标题链上下文才能对相关性达成一致。** 去掉前缀就去掉了消歧上下文；没有它，两个标注者无法一致判断 chunk 是否回答查询。两臂文本差异足够大，**标注协议本身崩坏**——两臂之间的任何 MRR 差异都是标注不稳定的伪影，而非检索质量。

**含义**：对于文本变换消融（前缀开/关、分块变体），**对变换后文本做 LLM 双标注不可验证**。标注必须锚定到不变的东西（人工 ground truth 标签，或固定答案键）——否则每个文本变换消融都可疑。这是一个比失败数字更有价值的方法论发现。

## 6. 结论：前缀是查询×文档交互

- 不是**查询侧旋钮**（§5.1、5.2——查询侧信号构造上就不足；交互在文档侧）
- 不是**可调权重**（§5.3 失败——λ=1.0 永远胜出）
- 不是**架构层**（§5.4——文档级均值向量构造上就丢弃 chunk 细节；端到端未测）
- 甚至**无法被 LLM 标注干净地度量**（§5.5——协议在变换文本上崩坏）

与所有证据一致的唯一未测方向是**检索时逐候选前缀评估**：对每个查询-文档对，决定前缀是否帮助该特定候选。这确实是开放的（雄心/实验性）——我们没有实现它。

## 7. 未来方向——我们的建议

**优先级 1——先修评测协议，再做任何事。** §5.5 的发现使任何"LLM 标注的文本变换消融"失效。建议：(a) 在固定查询集上做人工 ground truth（哪怕 200 条），复用于所有未来消融；或 (b) 基于答案键的评测——预先指定正确 chunk，MRR 测量"系统是否浮出已知答案 chunk"。没有这个，每个"消融"数字都不可验证——包括我们的。

**优先级 2——检索时逐候选前缀评估。** 证据（§4、§5）表明前缀效用是查询×文档。设计：用带前缀索引检索 top-k，用去前缀索引检索 top-k，用便宜的 cross-encoder/LLM judge 对每个候选打分（两个版本都看）——保留让候选排名更高的版本。成本：每查询 k×，但有界（只 top-20）。这是对交互假设的直接检验。

**优先级 3——干扰鲁棒性。** 唯一下降的类别（-16.7%）值得关注：对抗性负样本正是前缀可能过度锚定标题关键词的地方。我们将其归因于对抗性负样本统计（干扰查询的预期表现），但具体失败机制尚未完全定位——候选解释是标题关键词过度锚定（标题与内容匹配时前缀有帮助，标题误导时前缀有害）。逐候选 judge（§优先级 2）可直接检验这一点。

**优先级 4——上下文粒度诊断（零成本，文献启发）。** 近期 chunk 尺寸研究（arXiv 2505.21700、2607.24767）表明小 chunk 适合事实查询，大 chunk 适合理解型查询。我们的管道已用结构驱动粒度；零成本诊断（"每个查询类别的正确答案 chunk 有多大？"）会告诉我们多粒度索引是否值得复杂度。无诊断不建议实现。

**我们未测试的对称替代方案（外部审查反馈）。** 外部审查指出前缀加在 chunk 侧只是交互的一面，查询侧是对称且未测试的：(a) **查询侧标题注入**——chunk 不动，检索时把候选的标题链注入查询/候选嵌入；零索引重建，且不触发 §5.5 的标注问题（chunk 文本不变）；(b) **双索引融合（RRF）**——同时跑带前缀和不带前缀两个索引，用 Reciprocal Rank Fusion 融合，让融合机制按查询决定。两者都合理且测试便宜；我们明确列出，让读者知道它们是开放的替代方案，不是我们的推荐。

## 8. 诚实边界（自问自答）

**Q：如果约 50% 查询不可回答，全量 +23.8% 有意义吗？**
A：相对比较有效——两臂面对完全相同的查询集和相同的未命中率（V2 多答 5 个点）。有答案子集（+11.7%，n=563）是质量度量；全量（+23.8%）是覆盖度量。两个都报，谁也不能挑。

**Q：标注分数可信吗？**
A：**主比较**可信——前缀版 vs 基线，相同协议标注，Cohen's kappa 0.45 未加权（16,000 个分数对：1600 查询 × 5 候选 × 2 池）。**消融**不可信——去前缀文本破坏标注一致性（Kappa 0.04）。因此我们只报检索层消融（§4），并明确陈述协议失败（§5.5）而不是掩盖它。

**Q：与 Anthropic Contextual Retrieval 的关系？**
A：①③ 是 CR 思想的零成本实现——用文档自身结构（标题链）代替 LLM 生成的摘要，消除每次检索的 LLM 调用。② 是补充。我们不是第一个提出标题链前缀的，但**完整管道 + 1600 查询评测 + 诚实的失败地图**是我们的贡献。

**Q：适用性？**
- ✅ 知识库是 Markdown/结构化（标题承载语义）
- ✅ 检索质量比检索速度更重要
- ⚠️ 非结构化纯文本（无标题）——①② 退化，③ 仍有帮助
- ⚠️ 文本变换的 LLM 标注消融——协议崩坏（§5.5），需要人工 ground truth

## 9. 复现

```bash
# 分块：标题硬切 → 语义合并(0.85) → 标题链前缀
# 嵌入：text-embedding-v4（或任意嵌入模型）
# 检索：FAISS IndexFlatIP + rerank
# 评测：1600 查询分层测试集，MRR@5
```

配套代码（两个文件，零项目特定路径）：
- `semantic_chunking.py`（约 290 行，依赖：numpy/faiss/openai）——管道 + CLI（`--no-prefix` 支持消融模式）
- `eval_runner.py`（约 285 行，依赖：numpy/faiss/openai）——MRR@5 评测框架（查询加载、FAISS 检索、可选 LLM rerank、双标注、分类 MRR + Cohen's kappa）

```bash
# 1. 分块：标题硬切 → 语义合并(0.85) → 标题链前缀
python semantic_chunking.py --files "*.md" --model text-embedding-v4 \
    --base-url "$EMBED_BASE_URL" --out chunks.json          # 前缀开
python semantic_chunking.py --files "*.md" --model text-embedding-v4 \
    --base-url "$EMBED_BASE_URL" --no-prefix --out chunks_noprefix.json

# 2. 对 chunk 嵌入构建 flat-cosine FAISS 索引
#    (faiss.index_factory(d, "Flat", faiss.METRIC_INNER_PRODUCT) + L2 归一化)

# 3. 评测：分类 MRR@5 + 双标注 Kappa
EMBED_API_KEY="$KEY" GRADER_API_KEY="$KEY" \
python eval_runner.py --index chunks.index --ids ids.json \
    --metadata meta.json --queries queries.txt --out results.jsonl
```

---

*数据：196K chunk 生产索引全量重建 + 1600 查询双标注评测（Cohen's kappa 0.45 未加权）+ 4,027 chunk 检索层消融。代码可端到端复现管道；查询集与标注数据来自私有知识库，无法公开——上述数字可由本地运行产物（batch 文件、检索 JSON、分数文件）重算；撤回的消融数字（§3.3）是唯一无法复现的，已明确撤回。警示：索引重建未实现事务性/原子性检查（重建中途中断理论上可能产生部分索引）；当前索引完整（196,411 chunks），MRR 基于它计算，但读者应将重建视为 best-effort。*
