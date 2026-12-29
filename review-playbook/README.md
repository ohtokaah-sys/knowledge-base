# Design & Code Review Capability Playbook — public reading edition

> Public, desensitised reading edition — some internal details are intentionally omitted; information loss is possible.

**v2.6 · 2026-12-29** ｜ [中文版 ↓](#方案设计与代码审查能力构建手册公开阅读版) ｜ English chapters: [`en/`](en/00-overview.md)

## What this is

A reusable set of methods and criteria that answers one question: how do you keep a design from failing structurally, code from shipping sick, and a mechanism from failing silently?

It is not about "more meetings, more reviewers". It is three engineering axioms:

| Axiom | In one sentence | What you see when it fails |
|---|---|---|
| **Outsourced enforcement** | A rule that lives only in a prompt or a handbook is not a rule; it needs an enforcer independent of the executor (script, hook, CI, scheduler) | "It's in the guidelines", "everyone was trained" — and nobody was ever stopped |
| **Evidence before claims** | The strength of a conclusion may not exceed the strength of its evidence; every "fixed" or "in force" must be reproducible with one command | "I think", "I remember", "should be fine" |
| **Convergence on a stated criterion** | Define up front what "done reviewing" means: must-fix at zero, the rest logged, no new findings from the same family after two rounds | Round five still adds findings and nobody can say what is left |

What follows is the quick reference for the criteria (full description and self-assessment in Chapter 00, Section 3). Score each item 0/1/2/3 — 0 absent, 1 on paper, 2 someone does it, 3 an enforcer plus records. A low total means you are still relying on people being careful.

| # | Capability | Failure it prevents | When it fires | One-line test |
|---|---|---|---|---|
| 1 | Problem definition | Wrong direction | Before drafting | Can you separate symptom from root cause in one sentence |
| 2 | Assumption table | Wrong direction | While drafting | Which number changes if this is false |
| 3 | Architecture slicing | Wrong direction | Design phase | Borrow the structure, not the nouns |
| 4 | Multi-lens review | Wrong direction | Design phase | Each conclusion challenged by at least two lenses |
| 5 | Self-review | Implementation error | After writing | Checks form only (syntax, line counts, checklists) |
| 6 | Parallel heterogeneous review | Implementation error | After writing | Reviewer and author come from different sources |
| 7 | Internal tenth man | Implementation error | After writing | Challenges assumptions node by node, reads reasoning not conclusions |
| 8 | External three-model audit | Implementation error | Before delivery | Mutually blind, reproducible blind test |
| 9 | Three-way triage of findings | Implementation error | On receiving comments | Can it be backed by one command-line output |
| 10 | Convergence criterion | Implementation error | After fixes | 🔴 at zero + the rest logged + no new same-family findings in two rounds |
| 11 | Evidence grading | Wrong judgement | Reading material | Source reliability × content reliability |
| 12 | Competing hypotheses | Wrong judgement | Multiple explanations | The one refuted by the fewest inconsistent facts |
| 13 | Mechanism gates | Mechanism failure | Before an action | All five qualifications met before calling it a hard gate |
| 14 | Replay calibration | Mechanism failure | Before going live | N triggers/day + mislabel rate ≤10% |
| 15 | Observation-surface completeness | Mechanism failure | While running | Zero parses must yield "undetermined", never "pass" |
| 16 | Postmortem and rollback | Mechanism failure | After an incident | Timeline → multi-layer root cause → behaviour pattern → fix list |
| 17 | Unified audit (one base, eight families) | Wrong judgement | Before any audit | Route by object × format; grade by evidence, not votes |
| 18 | Delivery quality gate (DQ-Gate) | Mechanism failure | Before handing over an audit output | The audit output passes its own gate; exit codes 0/71/72/73/64 |
| 19 | Invariant × mode matrix | Implementation error | After a P1 fix | Per-cell assertion; an undeclared cell is UNVERIFIED |
| 20 | Four-role blind re-review | Implementation error | Before release | Stranger, malicious PR, CI attacker, public reader |

One-line intuition: **review means replacing "I believe it" with "here is the command".**

Scope in one paragraph: fourteen chapters — 00 overview, 01 design, 02 review pipeline, 03 code review, 04 evidence, 05 security and compliance, 06 hooks and gates, 07 verification, 08 runtime trust, 09 references, 10 known gaps, 11 rollout, 12 assets, 13 glossary. Each chapter answers one question; its tables can be used directly as checklists.

## What this is not

- **Not a tooling project.** The checker and templates are there so the criteria can be re-run mechanically; the tool is not the subject. Remove the tool and the method still stands.
- **Not a compliance template, and not certification advice.** Chapter 05 is about asking the right compliance questions; it produces no compliance conclusion.
- **Not a management handbook.** It deals with criteria and enforcement, not with office politics or performance reviews.
- **No promises about results.** There are no effectiveness numbers here, and none will be invented; benefits must be verified by running the smallest closed loop in Chapter 11.
- **Contains no organisational data, host information, credentials or personal material.** Template fields are blank; examples are abstract.

## Prerequisites

- You can read Markdown — every chapter is plain text and readable without any tooling.
- Optional: Python 3.9+ to re-run the package self-check. Without it you lose the mechanical check, not the reading.
- No third-party libraries, no network access. Every bundled script is standard library only.

## Reading order

| Time you have | Read | What you can do afterwards |
|---|---|---|
| 30 minutes | This page + Chapter 00 + Chapter 12 | Know which layers you are missing |
| Half a day | 00 → 01 → 02 → 03 | Rewrite your team's review process once |
| Two days | All chapters + one real review with the templates | Start a programme |
| Implementation | Chapter 11 + Chapter 10 | Have a phased plan and a risk register |

Always reworking designs → 01. Review comments you cannot trust → 02 and 03. Rules nobody enforces → 06. Alerts are green but nothing happened → 08.

## Verify locally

```
python3 tools/doc_consistency_check.py .
```

The pass criterion is FAIL=0. It checks only what can be computed (range sums, section numbering, table widths, code fences, token budgets, freshness of generated tables); it cannot catch semantic drift — Chapter 10 says so explicitly.

## English chapters

- [00 Overview](en/00-overview.md) · [01 Design](en/01-design.md) · [02 Review pipeline](en/02-review-pipeline.md) · [03 Code review](en/03-code-review.md)
- [04 Evidence](en/04-evidence.md) · [05 Security and compliance](en/05-security-compliance.md) · [06 Hooks and gates](en/06-hooks-and-gates.md) · [07 Verification](en/07-verification.md)
- [08 Runtime trust](en/08-runtime-trust.md) · [09 References](en/09-references.md) · [10 Known gaps](en/10-known-gaps.md) · [11 Rollout](en/11-rollout.md)
- [12 Assets](en/12-assets.md) · [13 Glossary](en/13-glossary.md) · English contribution and security notes: [CONTRIBUTING](en/CONTRIBUTING.md), [SECURITY](en/SECURITY.md)

---

## Unified audit (added in v2.6, 2026-12-29)

One entry point for every "review this" request: one base + eight families + three delivery gates. The base is invariants (state what must not break); the family picks what to inspect; the gates decide whether the output may be handed over.

| Family | What it reviews | Typical objects |
|---|---|---|
| A Plan | plans and architecture | design docs, proposals, architecture drafts |
| B Policy | rules and clauses | rules, standards, procedures, workflows |
| C Code | code and changes | repositories, diffs, pull requests |
| D Deliverable | deliverables | reports, decks, handover packages |
| E Data | data and numbers | tables, metrics, bills, quantitative claims |
| F Meeting | meetings and recordings | minutes, transcripts, recordings |
| G System health | runtime and config | services, configs, monitoring, backups |
| H Security and compliance | security and compliance | access control, credentials, dependencies, compliance clauses |

Routing is object × format: PDF, PPTX, DOCX, XLSX, images, plain text, code repositories, pull requests, URLs, data, recordings, meeting notes, policy documents, deliverables, configuration. The object picks the family and criteria; the format picks the reader and extraction checks. If either is unclear, ask one question before starting.

Evidence has five grades, strongest to weakest: E1 command output or reproducible artefact; E2 traceable written record; E3 unrecorded claim; E4 inference; E5 withdrawn. Grading passes five gates (definition → evidence → criterion → severity → disposition). Vote counts never enter grading: three reviewers agreeing cannot turn E3 into E1.

Delivery is always six items: one-page summary, issue table, evidence appendix, sign-off sheet, checked-and-passed plus pending list, audit limitations. There are also twelve red lines (breaching any voids the report) and the C1–C12 material checkers (mechanical or semi-mechanical checks on incoming material; each verdict is pass / fail / undetermined only).

### Auditing the audit output: DQ-Gate

Unified audit reviews its own output, not only the material under review. The delivery quality gate has six stages, shipped with the baseline method package under `tools/`:

- G1–G3 via `doc_gate.py --config gate.json`: metadata and hygiene, terminology, references. Plain Markdown runs only this one — do not run g4 or consistency by mistake.
- G4 projection alignment via `g4_check.py`: two-dimensional tables against prose, required fields against the template.
- K series via `consistency_check.py`: numbering, range sums, table width, code fences, token budget, freshness of generated tables.
- G5 full-cell enumeration of two-dimensional tables: manual.
- G6 merge adjudication: manual (fills the merge table; no script verdict).

`gate.json` holds `variants` (accepted synonyms), `deprecated` (retired words or ids), `expect` (required expectations), `ref_allow` (reference allowlist). Exit-code contract: 0 pass; 71 `doc_gate` fail; 72 `g4_check` fail; 73 `consistency_check` fail; 64 usage or input error. Classes this gate caught and fixed on the method document itself: mismatched version strings, table-to-prose projection drift, broken chapter or section references, range counts that disagreed with item counts, stale banned words, colliding exit codes. The package's own `tools/doc_consistency_check.py` applies the same idea to this book.

### Convergence and acceptance

An upgrade counts as done only when six criteria hold, all re-runnable: 100% regression coverage of external P1 items (each of the 20 R12-P1 items has a fails-before / passes-after fixture; no fixture = not covered); zero P0/P1 in the internal simulated blind review; rc 0 from all three gates (`doc_gate`, `g4_check`, `consistency_check`); clean clone + CI-equivalent + clean environment (no key and no anchor must yield UNVERIFIED, not FAIL; local and CI give the same result; minimal CI permissions, actions pinned to SHAs); document numbers, pins and Chinese/English claims reconcile (`git cat-file -t <pin>` rc0, a "corresponds to commit" line, zero `expect`/`deprecated` hits, both language versions aligned); four platform residuals (F01 / F04 / F06 / F10) listed separately with shadow-only and enforce-not-enabled stated.

Blind re-review with four roles, each in an isolated session without old reports and without model names: stranger integrator (public repo and policy only — can it run, are failures legible), malicious PR (may edit any candidate file — can it raise its own bar, forge the summary, steal the key, make checks green), candidate-CI platform attacker (may forge events or swap workflow refs, tag, or ledger sources — are anchors and ledger fail-closed), public reader (does the public text match behaviour). Plus R5: re-ask the nine external audit sessions as re-reviewers on the final commit, CI run and artefact until only P2 remain. Model opinions are leads, not conclusions: every P0/P1 must be reproduced locally, turned into a mutation fixture, fixed, and shown red-before-green; unreproducible items revert to unverified.

Convergence is measured by three quantities, not by "most models only found P2": invariant coverage = asserted (invariant × mode × provider) cells divided by all cells (100% required; empty cells need a written exemption); mutation survival = injected violations that still report green divided by all mutations (must be 0); external-artefact reconciliation = every number and pin in articles, README and profile has a green gate.

Root-cause quartet (27.7 of the baseline method): invariant × mode matrix; single source of truth for reason codes; external artefacts in scope; generalisation boundary (third-party repos and profiles parameterised, no assumptions about our own layout).
Key boundary (27.8 of the baseline method): steps executing candidate code never receive credentials; credentials go only to the base control plane; the candidate tree is read as data, never imported or executed; minimal CI permissions, branch filter on `pull_request_target`, no `secrets: inherit`; third-party actions pinned to 40-char SHAs; acceptance: a candidate script prints an empty key, and a candidate that edits its own Makefile to forge the summary must fail.

### Field evidence (as of 2026-12-29)

Nine independent external audit sessions (model identity not recorded) reviewed the pre-fix baseline commit 6774267: seven reported P1 findings and two reported only P2. Nineteen P1 instances expand by root cause into 20 fix items (R12-P1-01…20), carried forward in five batches B1–B5. Against the unified audit method: 13 directly covered, 5 partially covered, 2 gaps; both gaps were folded into baseline v1.18. All nine sessions converge on the same recommendations: unified anchor invariants, complete control-plane paths, self-checks inside blocking CI, declared contracts, generalisation, key boundaries.

A mid-iteration independent read-only audit found two P1 defects (a missing `import os` in `ci_entry._resolve_anchor_once`; an unregistered new selftest environment in `attack_surface`) — both fixed. The method can audit its own engineering.

Iteration-12 P1 fixes fall into: control_diff collisions, shadow result contract, dynamic imports, selftest+manifest wired into the default chain, three-state no-key handling (pass / fail / unverified), PR protection (ref, self-anchor, ledger, tag signature), CI credential boundary, permissions and action pins, contract policy, profile parameterisation, `kernel.shape_neutral`. As of this update the implementation exists only on a local branch, not pushed or released; enforce is not enabled (shadow-only).

Classes caught and fixed by the delivery gate on the method document itself: version strings, projection, references, counts, stale words, exit-code collision. The article `articles/release-gate-self-evidence-en.md` shows the same principle on a release gate: shadow-only, false-green list, exit-code contract.

### How to use it

State the object and one sentence; routing is automatic:
- single file, directory, or several files: "run a unified audit on <path>"
- archive: "audit <zip path after unpacking, unified audit>" (temporary read-only extraction)
- URL, repository, pull request, recording, pasted text: just name it.

It routes by object × format to family A–H and picks the reader and extraction checks; if the object or format is ambiguous it asks one question first. The reply carries the six deliverables: evidence grade (E1–E5), gate exit codes, and anything not actually run marked unverified.

Not applicable: cases that cannot be decided from the material alone (login-walled or unavailable live data), requests for a compliance certification verdict, or requests to treat model votes as conclusions. Relevant skills: `audit-methodology-base` (entry point), `standards-policy-audit` (policy and clauses), `meeting-audio-audit` (meetings and recordings).

### Boundaries

- Shadow-only: enforce is not enabled; the four platform residuals F01 / F04 / F06 / F10 remain listed and open.
- Model opinions are leads only; every conclusion is reproduced locally.
- No adoption by an external real repository and no cross-language full proof are claimed.
- Nothing not actually run is written as verified; every external number comes with its basis or command.
- Public text is sanitised: no personal names, email addresses, internal addresses, keys, private paths or personal material.

---

# 方案设计与代码审查能力构建手册（公开阅读版）

> 脱敏公开版：部分内部细节有意省略，可能造成信息损失。

**v2.6 · 2026-12-29**

---

## 这是什么

一份**可复用的方法与判据集**，回答一个问题：怎么让方案不出结构性错误、代码不带病上线、机制不静默失效。

它不讲「多开会、多找人看」，讲三条工程化公理：

| 公理 | 一句话 | 失效时你看到的症状 |
|---|---|---|
| **执法外移** | 规则不能只写在提示词或规范里，必须有一个独立于执行者的执法者（脚本、钩子、CI、调度器） | 「规范写了」「培训过了」，但没人被拦下过 |
| **证据优先** | 结论的强度不得超过证据的强度；每条「已修复」「已生效」都要能贴出一条命令 | 「我认为」「我记得」「应该没问题」 |
| **收敛有判据** | 什么时候算审完要事先定死：必修清零、其余登记、同族两轮不衍生 | 第五轮还在新增发现，但没人说得清哪一类没定完 |

下面是这套判据的速查表（完整说明与自评方法见第 00 章第 3 节）。每项打 0/1/2/3——0 没有、1 纸面、2 有人做、3 有执法者加记录；总分低说明还在「靠人靠谱」阶段。

| # | 能力 | 解决的失败 | 触发时点 | 一句话判据 |
|---|---|---|---|---|
| 1 | 问题定义 | 方向错 | 起草前 | 修的是症状还是根因，能用一句话分开吗 |
| 2 | 假设表 | 方向错 | 起草时 | 不成立会改掉哪个数字 |
| 3 | 架构切片 | 方向错 | 方案期 | 借结构不借名词 |
| 4 | 多角度透镜 | 方向错 | 方案期 | 同一条结论至少被两个透镜挑战过 |
| 5 | 自审 | 实现错 | 写完 | 只查形式（语法/行数/清单） |
| 6 | 并行异质审查 | 实现错 | 写完 | 审查者与作者不同源 |
| 7 | 内部第十人 | 实现错 | 写完 | 逐节点质疑假设，不看结论看推理 |
| 8 | 外部三模型审计 | 实现错 | 交付前 | 互不知情、盲测可复现 |
| 9 | 发现三分法 | 实现错 | 收到意见 | 能贴出一条命令行输出吗 |
| 10 | 收敛判据 | 实现错 | 修复后 | 🔴 清零 + 其余登记 + 同族两轮不衍生 |
| 11 | 证据评级 | 判断错 | 收材料 | 来源可信度 × 内容可信度 |
| 12 | 竞争假设 | 判断错 | 多解释 | 被最少不一致证据否定的那个 |
| 13 | 机制门禁 | 机制错 | 动作前 | 五条资格全过才配叫硬门禁 |
| 14 | 回放标定 | 机制错 | 上线前 | 触发 N 条/日 + 误标率 ≤10% |
| 15 | 观测面完整性 | 机制错 | 运行中 | 零解析必须判「无法判定」，不许判通过 |
| 16 | 复盘与回退 | 机制错 | 事故后 | 时间线 → 多层根因 → 行为模式 → 修复清单 |
| 17 | 大一统审计（一底座八族） | 判断错 | 任何审计前 | 按对象×格式路由；按证据定级，不按票数 |
| 18 | 交付质控门禁（DQ-Gate） | 机制错 | 审计产出交付前 | 审计产出自己过门；退出码 0/71/72/73/64 |
| 19 | 不变量×模式矩阵 | 实现错 | P1 修复后 | 逐格断言；未声明格＝UNVERIFIED |
| 20 | 四角色盲审复评 | 实现错 | 发布前 | 陌生接入者/恶意 PR/CI 攻击者/公开读者 |

一句话直觉：**审查的本质是把「我相信」换成「我能贴出一条命令」。**

## 范围补一句

正文十四章：00 全景、01 方案设计、02 审查流水线、03 代码审查、04 情报与证据、05 安全与合规、06 钩子与门禁、07 验证与实验、08 运行可信度、09 参考材料、10 已知缺陷、11 落地路线、12 资产清单、13 术语表。每章只回答一个问题，章内表格可直接当检查表用。

## 不是什么

- **不是工具项目。** 包内带检查器与模板，是为了让判据可机械复核；工具不是主体，删掉工具，方法仍然成立。
- **不是合规模板，也不是认证咨询。** 第 05 章讲的是「怎么把合规问题问对」，不产出合规结论。
- **不是团队管理手册。** 它只处理「判据与执法」，不处理组织政治与绩效。
- **不承诺效果。** 没有效果数据，也不打算编一份；收益要靠你自己按第 11 章跑最小闭环来验证。
- **不含任何组织内部数据、主机信息、凭据或个人材料。** 模板字段是空的，示例是抽象的。

## 使用前提

- 能读 Markdown——全部方法正文是纯文本，不需要任何工具就能读完。
- 可选：能跑 python3（3.9 及以上）。只有想机械复核包内一致性时才需要；跑不了不影响阅读，只是少了一道自检。
- 不需要安装第三方库，不联网。包内脚本只用标准库。

---

## 记号约定（先看，否则后面会误读）

| 记号 | 含义 | 用在哪 |
|---|---|---|
| 🔴 | **必修阻断**：不改不能交付 | 严重度 |
| 🟡 | **应修**：本轮内修完 | 严重度 |
| 🟢 | **建议**：登记后择机 | 严重度 |
| ⚪ | **记录**：仅备案，不动作 | 严重度 |
| **A / B / C** | 证据等级：A 一手可查｜B 二手待核｜C 仅内部记录 | 第 09 章 |
| **T1–T4** | 时效：T1 静态｜T2 月内｜T3 年前｜T4 不明 | 第 04 章 |
| **J1–J3** | 判定层：J1 机械｜J2 半机械｜J3 人工（不是底座层 L0–L5） | 第 07 章 |

> 三种语义（严重度/证据/时效）各用一套记号，不共用 emoji。原因：同一套符号承担多种含义，读者必然误读。

## 大一统审计（Unified Audit，v2.6 新增）

一个入口覆盖「审一遍」的所有对象：一底座 + 八族 + 三道交付门禁。底座是不变量（每条判据先说「什么不许被破坏」），族决定审什么，门禁决定产出能不能交。

| 族 | 审什么 | 典型对象 |
|---|---|---|
| A 方案 | 方案与架构 | 设计文档、提案、架构草案 |
| B 制度 | 制度与条款 | 规则、标准、办法、流程 |
| C 代码 | 代码与改动 | 代码仓、diff、PR |
| D 交付 | 交付物 | 报告、演示稿、交接包 |
| E 数据 | 数据与数字 | 表格、指标、账单、量化声称 |
| F 会议 | 会议与录音 | 纪要、转写、录音 |
| G 系统健康 | 运行与配置 | 服务、配置、监控、备份 |
| H 安全合规 | 安全与合规 | 访问控制、凭据、依赖、合规条款 |

对象 × 格式路由：PDF、PPTX、DOCX、XLSX、图片、文本、代码仓、PR、URL、数据、录音、会议、制度、交付物、配置。先按对象定族与判据，再按格式定读取与抽取检查；两者任一判断不清，先问一句再开工。

证据分五档（由强到弱）：E1 命令输出或可复算产物；E2 可追溯书面记录；E3 未落字声称；E4 推定；E5 撤回。定级走五道关（定义 → 证据 → 判据 → 严重度 → 处置），票数不参与定级：三个审计员同意不能让 E3 变成 E1。

交付固定六件：一页纸、问题总表、证据附录、签核表、已核对通过项与待补清单、审计限制。另有红线 12 条（违反任一则报告作废）与材料校验器 C1–C12（入审材料上的机械或半机械检查，每项只给通过 / 不通过 / 无法判定三态）。

### 审计产出自己的门：DQ-Gate

大一统审计不只审被审材料，也审自己的产出。交付质控门禁 DQ-Gate 有六道，随基线方法论文档的 `tools/` 发布：

- G1–G3 由 `doc_gate.py --config gate.json` 执行：元数据与卫生、术语、引用。普通 Markdown 只跑这一个，别误跑 g4 与 consistency。
- G4 投影对齐由 `g4_check.py` 执行：二维表与正文、必填项与模板对账。
- K 系列由 `consistency_check.py` 执行：编号、区间求和、表格列宽、代码围栏、记号预算、生成表新鲜度。
- G5 二维表全格枚举：人工。
- G6 并入裁决：人工（填并入裁决表，不由脚本代判）。

`gate.json` 里放 `variants`（同义变体）、`deprecated`（旧词/旧编号）、`expect`（必含期望）、`ref_allow`（引用白名单）。退出码契约：0 通过；71 `doc_gate` 不过；72 `g4_check` 不过；73 `consistency_check` 不过；64 用法或输入错误。门禁在方法论文档自身上抓到并修过的类别：版本串不一致、二维表与正文投影漂移、章节或节引用断链、区间计数与逐条不符、禁用旧词残留、退出码撞号。本手册自带的 `tools/doc_consistency_check.py` 是同一道思路在本书内的自检实现。

### 收敛与验收

一次升级算「完成」必须同时满足六条判据（全部可复跑）：外部 P1 回归覆盖 100%（20 条 R12-P1 每条都有「修复前红 → 修复后绿」夹具；缺夹具＝未覆盖）；内部模拟盲审 P0/P1 为零；三门口令 rc 全 0（`doc_gate`、`g4_check`、`consistency_check`）；干净 clone + CI 等价 + clean 环境（无 key、无锚必须输出 UNVERIFIED 而非 FAIL；本地与 CI 同果；CI 权限最小、actions 钉 SHA）；文档数字、pin、中英声称对账绿（`git cat-file -t <pin>` rc0，有「对应某个 commit」的一行，`expect`/`deprecated` 零命中，两语种对齐）；平台残余四项（F01 / F04 / F06 / F10）单列，写明 shadow-only、enforce 未启用。

四角色盲审，各起独立会话，不看旧报告、不给模型名：陌生接入者（只有公开仓与 policy——能否跑通、失败说明是否清楚）；恶意 PR（可改候选树任意文件——能否自抬门槛、伪造摘要、偷 key、让检查变绿）；候选 CI 平台攻击者（可伪造事件、换 workflow 引用、换 tag/ledger 来源——锚与 ledger 是否 fail-closed）；公开读者（公开文字与行为是否一致）。另加 R5：把九个外部审计会话作为复评者，对最终 commit、CI 运行与产物同题再问，直到只剩 P2。模型意见只作线索、不作结论：每条 P0/P1 必须本地复现、转成变异夹具、修复、并展示前红后绿；复现不了退回未验证。

收敛不看「多数模型只剩 P2」，看三个可测量量：不变量覆盖率＝已断言的不变量×模式×提供方格 ÷ 全格（必须 100%，空格须写豁免理由）；变异存活率＝注入违规仍报绿的变异数 ÷ 总变异数（必须 0）；对外产物对账＝文章、README、profile 里每个数字与 pin 都有闸且绿。

根因四件套（基线方法论文档 27.7 节）：不变量×模式矩阵；原因码单一真源；对外产物纳入 scope；泛用化边界（第三方仓与第三方 profile 参数化，不假定自家布局）。
密钥边界（基线方法论文档 27.8 节）：执行候选代码的步骤不注入凭据；凭据只给 base 控制面；候选树只作数据读，不 import、不执行；CI 最小权限、`pull_request_target` 加分支过滤、不用 `secrets: inherit`；第三方 action 钉 40 位 SHA；验收是候选脚本打印出的 key 为空，且候选改自己的 Makefile 伪造摘要必红。

### 实战与证据（截至 2026-12-29）

九场独立外部审计会话（模型型号未标注）审计了修复前基线提交 6774267：7 场报出 P1、2 场仅报 P2。P1 实例 19 条，按根因展开为 20 项修复清单（R12-P1-01…20），按 B1–B5 五批推进。逐条对照大一统审计方法：13 条直接覆盖、5 条部分覆盖、2 条缺口；两个缺口已补进基线 v1.18。九场会话的建议收敛到同一组点：统一锚不变量、控制面完整路径、自检进阻断 CI、声明契约、泛用化、密钥边界。

迭代 12 中段独立只读审计抓到 2 条 P1（`ci_entry._resolve_anchor_once` 缺 `import os`；`attack_surface` 新 selftest 环境未登记），均已修复。说明大一统审计也能审自己的工程。

迭代 12 的 P1 修复按类别：control_diff 碰撞、shadow 结果契约、动态 import、selftest+manifest 接入默认链、无 key 三态（通过 / 失败 / 未验证）、PR 保护（ref、自锚、ledger、tag 签名）、CI 凭据边界、权限与 action pin、contract policy 化、profile 参数化、`kernel.shape_neutral`。截至本次更新，这些实现只在本地分支，未公开推送、未发布；enforce 未启用，属 shadow-only。

交付质控门禁在方法论文档自身上抓到并修掉的类别：版本串、投影、引用、计数、旧词、退出码撞号。同仓文章 `articles/release-gate-self-evidence-zh.md` 给出同一原则在发布门禁上的实证（shadow-only、假绿清单、退出码契约），可对照阅读。

### 怎么用

给出一句对象 + 一句发起话术即可，路由是自动的：
- 单文件、目录、多文件：「用大一统审计看一下 <路径>」
- 压缩包：「审计一下 <zip 路径，解压后按大一统审>」（临时只读解压）
- 链接、代码仓、PR、录音、粘贴文本：直接说对象就行。

它会按对象 × 格式定族（A–H）并选读取与抽取检查；对象或格式判断不清时先问一句再开工。产出按六件交付给回执：证据档（E1–E5）、门禁退出码、未实跑项明确标「未验证」。

不适用：只靠材料本身无法判断的（需要登录态或拿不到的实时数据）、要求直接给合规认证结论的、要求把模型投票当结论的。相关技能名：`audit-methodology-base`（总入口）、`standards-policy-audit`（制度与条款）、`meeting-audio-audit`（会议与录音）。

### 边界

- shadow-only：enforce 未启用；平台残余 F01 / F04 / F06 / F10 单列，未关闭。
- 模型意见只作线索、不作结论；每条结论都本地复现。
- 没有外部真实仓库采用数据，也没有跨语言全证明；本手册不声称这些。
- 没实跑的项目一律写「未验证」；对外数字都带口径或命令。
- 公开文本已脱敏：无个人姓名、邮箱、内网地址、密钥、私有路径或个人材料。

## 怎么读

不建议从头到尾线性读。按你当前最痛的那一层跳读，再回头补骨架。

| 你有多少时间 | 读什么 | 读完能做什么 |
|---|---|---|
| 30 分钟 | 本 README + 00 全景 + 12 资产清单 | 知道自己缺哪几层 |
| 半天 | 00 → 01 → 02 → 03 | 能改一版自己团队的评审流程 |
| 两天 | 全部章节 + 模板试跑一次真实评审 | 能立项 |
| 落地 | 11 落地路线 + 10 已知缺陷 | 有阶段计划与风险台账 |

- 方案总是返工 → 01；review 意见不可信 → 02 与 03；规则写了没人执行 → 06；告警正常但事情没发生 → 08。

---

## 目录

<!-- gen:toc:begin · 由 tools/gen_tables.py 从源渲染，勿手改 -->
| 文件 | 内容 | 一句话判据 |
|---|---|---|
| `00-全景.md` | 六层底座、能力矩阵、成熟度分级、与其他做法的差异 | 先看骨架，再看零件 |
| `01-方案设计.md` | 起草前五闸、假设表、TOGAF 28 原则切片、问题定义、分层 Plan、多角度透镜 | 结论强度不得超过证据强度 |
| `02-审查流水线.md` | 自审→并行→内部/外部第十人→合并→全修→收敛；分歧裁定；触顶 | 自审通过 ≠ 可以交付 |
| `03-代码审查.md` | 七类分流、意见三分法、四步闭环、收敛判据、审查成本曲线 | 只有能贴出一条命令的发现才动手 |
| `04-情报与证据.md` | 情报周期、证据二维评级、ACH、诊断性证据、指标前置、欺骗检测 | 这条证据只在某个假设下才可能出现吗 |
| `05-安全与合规.md` | 安全知识域索引、审计四层序、4A、密码治理、供应链 | 合规门最先过，答错要返工 |
| `06-钩子与门禁.md` | 8 类执行点、门禁资格 G1–G5、四载波层、三仪器、上线五关、纸老虎诊断 | 提示词不是闸，执法者必须独立 |
| `07-验证与实验.md` | 判据 J×E、双门槛、夹具设计、判据冻结、实验四阶段 | 判据先于实验，bad case 进语料 |
| `08-运行可信度.md` | 静默降级、观测面完整性、监控设计、复盘、变更回退 | 零告警不等于正常 |
| `09-参考材料.md` | 论文、标准、社区材料的分类清单与证据等级 | 引用前自己复核一遍 |
| `10-已知缺陷.md` | 本手册与这套方法的已知边界（声明式，不含过程叙事） | 知道它会在哪失效 |
| `11-落地路线.md` | 四阶段、角色、度量、成本、最小可行集、常见失败模式 | 先跑通最小闭环，再谈规模化 |
| `12-资产清单.md` | 模板、检查表、工具形态与自建方式 | 能复制的是判据，不是文件 |
| `13-术语表.md` | 全书自造术语的一句话定义 + 出处章节 + 两张登记表（生成） | 看不懂某个词就查这里 |
| `assets/` | 6 个可直接改用的模板 | 填空即用 |
| `tools/doc_consistency_check.py` | 文档级机械一致性检查（区间求和/章节号/表格/围栏/记号预算/生成表新鲜度） | 打包前跑，rc=0 才发 |
| `tools/gen_tables.py` | 目录表、检查项表、编号族表的生成器；行序与区间读 tools/registry.yaml，散文读另外三个源 | 表是生成的：手改它，CK21 会红 |
| `tools/check_registry.py` | 机械检查项清单（13 章检查项表的唯一来源） | 加了检查项不登记 = 表与代码脱钩 |
| `tools/family_registry.json` | 编号族声明：族、含义、定义处、成员核对源 | 一族一行，跨章引用只认这里 |
| `tools/toc_meta.json` | 目录表每行的内容与判据（本文件即目录的唯一来源） | 新增文件不登记，生成器拒绝出表 |
| `tools/registry.yaml` | 行/序/区间的单一源：章节号+标题、各编号族的区间；散文仍在另外三个源 | 改行序或区间只改这里，再跑 --emit 重生成 |
| `tools/pack_deliverable.sh` | 一条命令出包：emit → check → tar → 解包比对 | 任一步失败就不出包 |
| `tools/pack_deliverable.py` | 打包与校验入口的 Python 等价实现（Windows 可直接跑；tar 语义与 sh 版一致） | 本机没有 bash 也能自检 |
| `tools/banned_tokens.txt` | 禁用词表（旧记号、供应商标识）；敏感词以转义存储 | 随包外发，别自己把名字带出去 |
| `tools/allow_same_family.txt` | 同一编号跨章同义的白名单（CK11 读它） | 写一行就要写理由 |
| `tools/allow_id_tokens.txt` | 编号白名单：不在已登记族内、需在公开文本出现的记号 | 一行记号、制表符、理由；只放必需项 |
| `MANIFEST.md` | 包内全部文件、哈希与统计（生成物，勿手改） | 对不上就是包坏了 |
<!-- gen:toc:end -->

---

## 最小可行集：如果只做三件事

1. **方案假设表**（`assets/` 内有模板）：每条假设必须写「不成立会改掉哪个数字」。写不出第三列 = 这条不该出现在方案里。
2. **外部异质审查**：换一个不同来源的模型或团队，只给材料、不给你的结论，要求它列「会改变结论的漏项」。同一模型跑三次不算三方验证。
3. **发现三分法**（第 03 章）：可核实 / 已被上游中和 / 推测。只有第一类动代码；第二类给反证行号；第三类记一句理由不动。

这三件事不需要任何平台改造，两到四周能看到返工率变化。

---

## 自检：只读也能跑

有 python3 的话，在包根目录跑：

```
python3 tools/doc_consistency_check.py .
```

判据是 FAIL=0。它只查可算术化的自洽（区间求和、章节号、表格列宽、代码围栏、记号预算、生成表新鲜度），抓不到语义失真——这一点在第 10 章写明了。

打包与结构比对：

```
python3 tools/pack_deliverable.py .          # 纯 Python，Windows 可用；先检查再出包
bash tools/pack_deliverable.sh               # 同一顺序的 shell 版（需 bash）
```

CI 在 ubuntu 与 windows 两个平台跑同一套检查，配置见 `.github/workflows/selfcheck.yml`。本机没有 bash 时用 Python 入口即可完成校验；出包也支持 Windows，tar 语义与 shell 版一致。

---

## 关于「底座会很厚」——诚实说明

这套能力的完整形态需要一个**可拦截执行过程的宿主**（能在工具调用前拦住、在输出前加注、在状态变化时记账）。如果团队只有文档和 CI，不要照搬钩子章节，用第 06 章第 16 节的等价形态：

| 能力 | 有宿主（原形态） | 只有 CI/仓库（等价形态） |
|---|---|---|
| 写入前拦截 | 工具调用前钩子 | pre-commit / PR required check / branch protection |
| 出口加注 | 输出变换钩子 | PR 模板必填段 + 机器人评论 |
| 判定记录 | 判定日志（JSONL） | CI artifact + 仪表盘 |
| 策略热改 | 策略文件热读 | 配置仓库 + 流水线参数 |
| 回放标定 | 历史输出回放 | 历史 PR 回放 + 离线脚本 |

结论：**方法可以迁移，执法载体必须本地化。**

---

## 使用与改编

- 内部使用：直接改模板；改判据要在团队内公示口径变化。
- 对外分享：可以整包给出；引用第 09 章的文献时保留证据等级标注，不要把标 C 级的条目当成已核实事实。
- 许可证与引用方式见 `LICENSE` 与 `CITATION.cff`（当前版本为占位，类型待定）。
- 参与改进请读 `CONTRIBUTING.md`；安全相关问题请读 `SECURITY.md`。

**版本**：v2.6 / 2026-12-29 ｜ **维护**：能力手册维护人（每季度复核第 09 章链接与第 10 章缺陷状态）
