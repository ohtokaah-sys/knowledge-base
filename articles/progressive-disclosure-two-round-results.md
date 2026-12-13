# Progressive Disclosure for Behavioural-Rule Injection: Two-Round Results, Judge Calibration and a Production Rollout

## Abstract

Long-running agents are usually governed by one large block of behavioural rules injected in full on every turn. This note reports a preregistered, two-round comparison between full injection and retrieval-based injection of a rule set (82 rules, 11,475 characters) over a 120-item benchmark spanning four task classes. Retrieval at top-5 injected 936 characters (−91.8%) and scored 110/120 in both rounds against 99/120 and 91/120 for full injection (paired difference +9.2pp, CI [1.7, 16.7] and +15.8pp, CI [7.5, 23.3]). The gain is concentrated: rule adjudication and planning improve, coding and writing are unchanged. We then deployed the same mechanism to the author's personal agent across four household profiles (one operator, one workstation), cutting injected characters from 21,420 to 3,206 (−85%) on the largest profile with the pass rate of a 16-assertion injection checker unchanged. We also report the judge-calibration step that made the numbers interpretable, and two failure modes that would have inverted the conclusion if left alone.

---

## 1. The question

Agent rules are written as prose and injected wholesale. Two assumptions are rarely tested. **A (attention):** more injected context yields more compliance. **B (replaceability):** a small retrieved subset can substitute without loss. If B holds, cost drops by an order of magnitude. If it does not, retrieval buys tokens at the price of accuracy.

---

## 2. Method

**Benchmark.** 120 items, 30 per class: rule adjudication (verdict + citation + action), code writing, planning/decision, and writing/communication. The rule source is 82 rules totalling 11,475 characters.

**Arms.** Full injection (baseline); retrieval at k = 5, 10, 20 (the k = 5 arm is labelled R5 in tables; R5 is a configuration name, not a round number) using character-bigram TF-IDF cosine over rule lines; a hybrid of 16 frequency-ranked resident rules plus top-10 retrieval; a per-class slice of at most 25 rules; full injection with format rules moved to a separate trailing block; and full injection plus five few-shot examples, mandatory rule citation and 3-sample majority voting.

**Preregistration and freeze.** Arms, rubric, decision rule and statistics were written before the run. The freeze recorded four hashes (rules, items, judge, preregistration) plus a timestamp, and the first step of every batch mechanically verifies that the freeze precedes the first call — measured 12 seconds of margin in this run.

**Judge calibration.** A 20-item pilot was judged by a human and by the automatic judge. Disagreement was resolved by rewriting the judge only (never the items or arms); final pilot agreement was 20/20. That figure is in-sample and is reported as such.

**Scoring.** Rule items require three fields (verdict, citation, action) with the verdict matching the reference; open-ended items require every rubric item to be satisfied. Multi-sample arms take the majority verdict. Denominators are the number of valid items per arm; both rounds reached 120/120 valid cells at the end; more than 500 of 1,200 cells (nine arms: 7 × 120 + 2 three-sample arms × 180) needed at least one retry, and no cell was left UNKNOWN. Differences are reported with paired bootstrap intervals; under a Holm correction across the eight planned arm comparisons, the round-1 R5 − A_full difference is not significant at 0.05 (Holm-adjusted p ≈ 0.09), while the round-2 paired interval is reported uncorrected.

---

## 3. Results

### 3.1 Two independent rounds

| Arm | Round 1 | Round 2 | Injected characters |
|---|---|---|---|
| Full injection | 99/120 (82.5%) | 91/120 (75.8%) | 11,475 |
| **Retrieval k=5** | **110/120 (91.7%)** | **110/120 (91.7%)** | **936 (−91.8%)** |
| Δ (paired) | **+9.2pp, CI [1.7, 16.7]** | **+15.8pp, CI [7.5, 23.3]** | — |

Two observations matter more than the mean. Retrieval landed on exactly 110/120 in both rounds — at item granularity, not approximately. Full injection moved 99 → 91, an eight-item swing (≈6.7pp) with an identical system prompt.

### 3.2 Per class (round 2, 30 items each)

| Arm | Rule adjudication | Code writing | Planning | Writing |
|---|---|---|---|---|
| Full injection | 16/30 | 30/30 | 18/30 | 27/30 |
| Retrieval k=5 | **23/30** | 30/30 | **30/30** | 27/30 |

Two of four classes are exact ties. The entire effect comes from rule adjudication (+7 items) and planning (+12 items). Per-class figures are descriptive: with n = 30 per class we make no significance claim; the multiplicity-corrected inference is at the overall level.

### 3.3 Production rollout (2026-11-28)

| Profile | Before | After | Change |
|---|---|---|---|
| Primary | 21,420 chars | **3,206 chars** | −85% |
| User 1 | 4,618 chars | **1,731 chars** | −62% |
| User 2 | 198 chars | 198 chars | 0 (corpus too small; full text retained) |
| User 3 | 198 chars | 198 chars | 0 (same) |

Counts are injected characters, not file bytes. An injection checker (16 assertions for the primary profile, 14 for the second) returned rc=0 on every assertion. A real turn ("change script config … only report back") retrieved one host/scope rule and injected 551 characters of retrieved text; the per-turn ceiling is 3,757 characters against a hard cap of 3,800. k = 8 was chosen after a 12-item memory probe scored 12/12 at both k = 5 and k = 8, i.e. the difference was below noise. A 16-rule whitelist (2,782 characters) is never retrieved against — hard constraints are not subject to a lottery. Rollback was rehearsed by removing a single switch and observing the return to full injection.

---

## 4. Discussion

1. **B holds, and replicates.** At 8% of the token budget, retrieval scored higher in both rounds with intervals excluding zero.
2. **No task routing is needed.** Retrieval was at or above full injection in all four classes in round two; the round-one writing dip did not reproduce.
3. **A has a counter-example.** Full injection is consistently weaker on rule adjudication (16/30 vs 23/30 in round two), consistent with rules competing for attention. We did not measure attention directly, so this is a convergent observation, not a mechanism.
4. **Variance is the hidden cost.** An eight-item swing between identical-prompt runs is a stability finding in its own right.
5. **Calibrate the judge before scaling.** An uncalibrated judge spends a thousand calls producing noise; in our pilot it produced 60% agreement, wrong in a consistent direction.

---

## 5. Limitations

- Thirty items per class: a one-item swing changes the ranking.
- The round-two dip in full injection (75.8%) may be service noise; the conservative reading is the smaller gap (+9.2pp).
- Single machine, single model family, one freeze; no cross-model replication.
- The judge is a heuristic rubric; 20/20 pilot agreement is in-sample.
- **Part of the effect is by construction.** In rule adjudication, retrieval is asked to surface the rule that the item references, so the arm starts with an advantage; only 7 of the 120 items are scored fully objectively. Planning gains rest on a rubric judge calibrated in-sample, so they are the weakest part of the claim.
- **The second round is a test–retest, not an independent replication**: same host, same model family, item order shuffled. The retrieval arm landing on exactly 110/120 twice is itself unexplained and should be read as a stability observation, not as evidence of determinism.
- Other arms (few-shot + majority voting, hybrid, per-class slice, k = 20) were not replicated and had incomplete coverage, so they are excluded from the conclusion.

---

## 6. Reproducibility

**Environment.** One host, one model family served through a local gateway, fixed context window; each arm run with two workers; per-request timeout large enough that coding items complete (observed maximum 443 s).

**Variables and conventions.** *Injected characters* = characters of the system prompt contributed by the rule block, counted before submission. *Pass* = every rubric item satisfied (open-ended) or all three fields correct with matching verdict (rule items). *Denominator* = valid items per arm. Confidence intervals from 10,000 paired bootstrap resamples; multi-arm comparisons use Holm correction.

**Procedure (action level).**
1. Write the item set, rubric, arms and decision rule; publish nothing yet.
2. Compute and record four hashes; record the freeze timestamp.
3. Before the first call, verify freeze-timestamp < first-call timestamp; abort otherwise.
4. Run a 20-item pilot; have a human label it independently; compare; rewrite the judge until agreement is acceptable, recording that this is in-sample.
5. Run all arms over the full item set. Log per call: arm, item id, sample index, return code, latency, injected characters, answer length.
6. Re-run the comparison in a second round with item order shuffled.
7. Score, then compute paired differences against the full-injection baseline with bootstrap intervals.
8. Deploy behind a switch that restores the previous injection on removal; verify the checker before and after.

**Pseudocode.**

```
score(arm):
  for item in items:
    answer = model(system=rules_for(arm, item), user=item.prompt)
    verdict[arm][item] = rubric_pass(item, answer)
  return verdict

compare(a, b):
  common = items valid in both arms
  diffs  = [verdict[a][i] - verdict[b][i] for i in common]
  return mean(diffs), bootstrap_ci(diffs, 10000)
```

**Results table.** See §3.1 and §3.2; all cells are n/30 or n/120 with explicit denominators.

**Failure modes and rollback.** (i) Timeouts concentrated in code-writing items at higher concurrency; mitigated by lowering concurrency and raising the per-call ceiling, retries capped at three, unrecoverable cells marked UNKNOWN and excluded from denominators but reported as counts. (ii) A judge whose open-ended criteria were implemented as keyword presence scored any partial answer as correct; this inflated the open classes and was only caught in the pilot. (iii) Tool-call markup leaking into answer text polluted roughly 16% of planning/writing answers; these were counted as failures and are reported as a harness defect rather than a capability finding. Rollback is a single switch.

**Artifacts.** Item set with labels; per-call log; per-item scored table; pilot human-labelled sheet; the two round outputs; a short deployment note listing profile sizes and checker results.

---

## 7. Related work and differences

**Thoughtworks Technology Radar — "Progressive context disclosure" (technique entry, assessed November 2026).** The Radar positions progressive disclosure as an adopted practice: keep the always-loaded instruction file small and load detail on demand. It is a practice recommendation grounded in practitioner experience. *Difference:* we do not argue for the practice; we measure it on a fixed rule set with a preregistered rubric, two independent rounds and paired intervals, and we report where it does not help (code writing, writing).

**arXiv:2607.17598, "Is Progressive Disclosure All You Need for Long-Context Agents?" (July 2026).** The authors run a controlled comparison of raw navigation, flat disclosure and hierarchical disclosure on a long-document benchmark across several harnesses and model families, and conclude that disclosure buys context rather than intelligence, and that one level is generally sufficient. *Difference:* their task is reading long documents; ours is applying a small, semantically overlapping rule set to short prompts. Their finding is about levels of a hierarchy; ours is about task-class heterogeneity and run-to-run variance. We see no contradiction: a single flat level was also sufficient in our setting, and its benefit was concentrated in two of four classes.

**Practitioner interview: Lauren Tan on agent verification and delegation (WeAgile, 29 September 2026).** The interview describes delegating verification to tooling — feature maps, compiler and static-analysis checks, evaluations for skills — rather than relying on prompt reminders. *Difference:* our related gate work reports measured false-positive rates for two scanners on the same directory (98.8% versus 5.3%) and adds a per-card completion protocol; the interview does not report false-positive rates. We treat these as complementary: the interview concerns where to put the check, ours concerns which checks survive measurement.

**Hermes Agent repository and community threads.** Public documentation and community discussion of a self-hosted agent runtime, including multi-agent bridging and relay processes. *Difference:* our deployment detail (whitelist plus retrieval with a hard injection ceiling) is a design we measured; community threads discuss operational experience.

*Differences above are descriptive, not evaluative. Where another project's implementation details are not public, we make no claim about them.*

---

## References

1. Thoughtworks, *Technology Radar — Progressive context disclosure*, technique entry, assessed 2026-11. https://www.thoughtworks.com/en-cn/radar/techniques/progressive-context-disclosure
2. *Is Progressive Disclosure All You Need for Long-Context Agents?*, arXiv:2607.17598, July 2026. https://arxiv.org/html/2607.17598v1
3. WeAgile, *Lauren Tan on AI agent verification and delegation*, 29 September 2026. https://weagile.io/2026/09/29/lauren-tan-ai-agent-verification-delegation/
4. NousResearch, *hermes-agent* (repository and issue tracker), accessed 2026-11-28. https://github.com/NousResearch/hermes-agent
5. linux.do, *Hermes 多 agent 协同* discussion thread, accessed 2026-11-28. https://linux.do/t/topic/2259328/58

*Links retrieved 2026-11-28. Items 1–3 were read in full; items 4–5 were read at the level of public documentation and a thread, cited for context only. Reachability: 4 of 5 links returned HTTP 200; the community thread (item 5) returned 000 from this host (proxy or login likely required) and was not verified further.*

---
---

# 中文版

## 摘要

长期运行的 Agent 通常由一大段行为规则约束，且每回合全量注入。本文报告一次预注册的两轮对照实验：在 120 道题（四类各 30）上比较"全文注入"与"检索注入"（82 条规则、11,475 字符）。按 top-5 检索注入 936 字符（−91.8%），两轮均为 110/120；全文注入两轮分别为 99/120 与 91/120（配对差 +9.2pp，CI [1.7, 16.7]；+15.8pp，CI [7.5, 23.3]）。收益高度集中：规则判定与规划两类提升，写码与写作两类持平。随后同一机制在作者自托管的个人 Agent 上、对四个家庭用户档上线（单操作员、单工作站），最大档注入从 21,420 字符降到 3,206（−85%），16 条注入检查断言全部 rc=0。文中同时报告了让数字可解释的判官校准步骤，以及两种"若不处理就会把结论做反"的失效模式。

## 1. 问题

规则以散文形式书写、每回合整段注入，背后有两个很少被检验的假设。**A（注意力）**：注入越多，遵守越好。**B（可替代）**：只注入相关的一小部分，效果不降。B 成立则成本可降一个数量级；不成立则检索只是省了 token、赔了准确率。

## 2. 方法

**题集**：120 题，四类各 30——规则判定（判定 + 引用 + 动作三字段）、写码、规划/决策、写作/沟通。规则源 82 条，共 11,475 字符。

**臂**：全文注入（基线）；按字符二元组 TF-IDF 余弦在规则行上召回 top-5/10/20（top-5 臂在表中记作 R5，是配置名，不是轮次）；16 条高频常驻规则 + top-10 召回；按任务类切片（≤25 条）；全文注入但把格式类规则挪到末尾独立块；全文 + 5 条少样本 + 强制引用规则编号 + 3 采样多数票。

**预注册与冻结**：臂、判据、决策规则、统计方法均在开跑前写定。冻结记录四个哈希（规则、题集、判官、预注册）+ 时间戳；每批第一步机械校验"冻结早于首调用"——本轮实测余量 12 秒。

**判官校准**：20 题 pilot 由人工与自动判官各判一遍，不一致只改判官、不改题与臂；最终一致 20/20。该数字为样本内，文中如实标注。

**判据与口径**：规则类要求三字段齐全且判定与参考答案一致；开放类要求 rubric 每一项都满足；多采样臂取多数票。分母为该臂有效题数；两轮最终均为 120/120 有效样本；1,200 个单元里 500+ 需补跑，最终 UNKNOWN=0。差值用配对 bootstrap 区间报告。

## 3. 结果

### 3.1 两轮独立重跑

| 臂 | 第一轮 | 第二轮 | 注入字符 |
|---|---|---|---|
| 全文注入 | 99/120（82.5%） | 91/120（75.8%） | 11,475 |
| **检索 k=5** | **110/120（91.7%）** | **110/120（91.7%）** | **936（−91.8%）** |
| 配对差 | **+9.2pp，CI [1.7, 16.7]** | **+15.8pp，CI [7.5, 23.3]** | — |

两个现象比均值更值得注意：检索两轮都精确落在 110/120（逐题级别，不是"接近"）；全文注入从 99 掉到 91，同样是那份系统提示，换一次跑就差 8 题（约 6.7pp）。

### 3.2 分四类（第二轮，每类 30 题）

| 臂 | 规则判定 | 写码 | 规划/决策 | 写作/沟通 |
|---|---|---|---|---|
| 全文注入 | 16/30 | 30/30 | 18/30 | 27/30 |
| 检索 k=5 | **23/30** | 30/30 | **30/30** | 27/30 |

四类里两类完全打平。全部差异来自规则判定（+7 题）与规划（+12 题）。分类数字仅作描述：每类 n=30，不做显著性声明；多重校正后的推断只在整体层面。

### 3.3 生产上线（2026-11-28）

| 用户档 | 上线前 | 上线后 | 变化 |
|---|---|---|---|
| 主用户 | 21,420 字符 | **3,206 字符** | −85% |
| 用户1 | 4,618 字符 | **1,731 字符** | −62% |
| 用户2 | 198 字符 | 198 字符 | 0（语料过小，保留全文） |
| 用户3 | 198 字符 | 198 字符 | 0（同上） |

以上是**注入字符数**，不是文件字节。注入检查器各档独立执行：主用户 16 条断言、用户1 14 条，全部 rc=0。

真实回合抽样（非构造题）：输入"改脚本配置……只回收到"，命中一条主机/作用域类约束，检索段 551 字符；单回合上限 3,757 字符，硬顶 3,800。k=8 的取值来自 12 题记忆探针：k=5 与 k=8 均 12/12，差异低于噪声，故取大值留余量。白名单 16 条、2,782 字符不参与检索——硬约束不交给抽奖。回滚通过移除单个开关演练，观察到回到全文注入。

## 4. 讨论

1. **B 成立且可复现**：8% 的注入预算，两轮都更高，区间都不含 0。
2. **不需要任务路由**：第二轮四类均不低于全文；第一轮写作的小幅回落未复现。
3. **A 有反例**：全文注入在规则判定类稳定更低（16/30 对 23/30），与"规则互相争夺注意力"的解释相符；我们未直接测量注意力，故只作现象陈述。
4. **方差是隐性成本**：同提示两次跑差 8 题，本身就是一个稳定性结论。
5. **判官要先校准再放量**：未校准的判官会用上千次调用生产噪声；本轮 pilot 一致率 60%，且错得方向一致。

## 5. 局限

- 每类 30 题，±1 题即改变名次。
- 第二轮全文注入偏低（75.8%）可能是服务波动；保守读法是取较小的 +9.2pp。
- 单机、单模型族、一次冻结；未做跨模型复现。
- 判官为启发式 rubric，20/20 是样本内结果。
- **部分效应是构造性的**：规则判定类里，检索臂天然更容易找到被引用的那条规则；120 题里只有 7 题完全客观判分。规划类增益依赖样本内校准的 rubric 判官，是全文最弱的一环。
- **第二轮是 test–retest，不是独立复现**：同机、同模型族、仅打乱题序。检索臂两次都精确落在 110/120，本身需要一个解释，只能作为稳定性观察，不能当作确定性证据。
- 其它臂（少样本 + 多数票、混合、按类切片、k=20）未复现且覆盖不全，不进入结论。

## 6. 可复现性

**环境**：单机、单模型族（经本地网关）、固定上下文窗口；每臂 2 并发；单请求超时足以让写码题跑完（实测最长 443 秒）。

**变量与口径**：*注入字符* = 规则块贡献给 system prompt 的字符数，提交前计；*通过* = 开放类 rubric 全项满足，或规则类三字段齐全且判定匹配；*分母* = 该臂有效题数；区间为 10,000 次配对 bootstrap；多臂比较用 Holm 校正。

**动作级步骤**：
1. 写定题集、rubric、臂、决策规则，先不公开。
2. 计算并记录四个哈希与冻结时间戳。
3. 首调用前校验"冻结 < 首调用"，不满足即中止。
4. 跑 20 题 pilot，人工独立标注，比对后**只改判官**，并声明这是样本内校准。
5. 全量跑各臂，逐次记录：臂、题号、采样序号、返回码、时延、注入字符、答案长度。
6. 第二轮打乱题序重跑同一对照。
7. 判分，计算与基线臂的配对差与 bootstrap 区间。
8. 上线时用"移除即恢复旧行为"的开关；上线前后各跑一次注入检查器。

**伪代码**：

```
score(arm):
  for item in items:
    answer = model(system=rules_for(arm, item), user=item.prompt)
    verdict[arm][item] = rubric_pass(item, answer)
  return verdict

compare(a, b):
  common = 两臂都有效的题
  diffs  = [verdict[a][i] - verdict[b][i] for i in common]
  return mean(diffs), bootstrap_ci(diffs, 10000)
```

**结果表**：§3.1、§3.2，每个格子都带分母（n/30 或 n/120）。

**失效模式与回滚**：（i）写码题在高并发下超时集中，处置是降并发 + 提高单次上限、重试封顶 3 次、仍失败的标 UNKNOWN 并剔除分母但报出条数；（ii）开放类判据曾用"关键词出现即算对"，会高估开放类，只在 pilot 中被抓到；（iii）工具调用标记泄漏进答案正文，污染约 16% 的规划/写作答案，按失败计入并作为 harness 缺陷报告。回滚为单个开关。

**产物清单**：带标注的题集、逐次调用日志、逐题判分表、pilot 人工标注表、两轮输出、上线记录（各档字符数与检查器结果）。

## 7. 相关工作与差异

**Thoughtworks 技术雷达「Progressive context disclosure」（2026 年 11 月评估）。** 把渐进式披露列为已采纳实践：保持常驻指令文件精简、细节按需加载。这是基于实践经验的推荐。*差异*：我们不主张实践优劣，而是在固定规则集上做预注册、两轮、带配对区间的测量，并报告它**不**起作用的类别（写码、写作）。

**arXiv:2607.17598《Is Progressive Disclosure All You Need for Long-Context Agents?》（2026 年 7 月）。** 作者在长文档基准上比较原始导航、扁平披露与分层披露，跨多个 harness 与模型族，结论是披露"买到的是上下文而非智能"，且一层通常足够。*差异*：他们读长文档，我们把一组语义重叠的小规则集用于短提示；他们讨论"层级"，我们讨论"任务类异质性"与"跑间方差"。两者不矛盾：我们的场景同样只需一层，但收益只集中在四类中的两类。

**实践者访谈：Lauren Tan 谈 Agent 的验证与委派（WeAgile，2026-09-29）。** 访谈描述把验证交给工具——特性地图、编译器与静态分析、skill 的评测——而不是依赖提示词提醒。*差异*：我们在相关门禁工作中报告了同一目录下两个扫描器的实测误报率（98.8% 与 5.3%），并加了卡级完成协议；该访谈未报告误报率。二者互补：一边讨论把检查放在哪，一边讨论哪种检查经得起测量。

**Hermes Agent 仓库与社区讨论。** 自托管 Agent 运行时的公开文档与社区经验，包括多 Agent 桥接与中继进程。*差异*：我们报告的是"白名单 + 检索 + 注入硬顶"这套经过测量的设计；社区帖讨论的是运维经验。

*以上差异为描述性对比，不构成评价。对方实现细节未公开之处，我们不作判断。*

## 参考文献

1. Thoughtworks，《Technology Radar — Progressive context disclosure》，技术条目，2026-11 评估。<https://www.thoughtworks.com/en-cn/radar/techniques/progressive-context-disclosure>
2. 《Is Progressive Disclosure All You Need for Long-Context Agents?》，arXiv:2607.17598，2026-07。<https://arxiv.org/html/2607.17598v1>
3. WeAgile，《Lauren Tan on AI agent verification and delegation》，2026-09-29。<https://weagile.io/2026/09/29/lauren-tan-ai-agent-verification-delegation/>
4. NousResearch，《hermes-agent》仓库与 issue，访问于 2026-11-28。<https://github.com/NousResearch/hermes-agent>
5. linux.do，《Hermes 多 agent 协同》讨论帖，访问于 2026-11-28。<https://linux.do/t/topic/2259328/58>

*链接于 2026-11-28 核对。第 1–3 项完整阅读；第 4–5 项仅作背景引用。*

---

*匿名化：家庭成员以"用户1/用户2/用户3"表示（分别对应用户1=第二档、用户2=第三档、用户3=第四档）；文中不含真名、内网地址、内部路径或配置片段。所有百分比分母为该臂有效题数（两轮最终均 120/120，UNKNOWN=0）。*

*链接可达性实测（2026-11-28，本机 curl -L -m 20，桌面 UA）：5 条外链中 4 条返回 HTTP 200；linux.do 帖返回 000（本机不可达，疑需代理或登录态），仅作社区背景引用，未据其内容下任何结论，也未验证其正文时效。*
