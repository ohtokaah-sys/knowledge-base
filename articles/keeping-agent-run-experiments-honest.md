# How to Keep an Agent-Run Experiment Honest: Preregistration, Freezing and the UNKNOWN Rule

## 1. The Problem

The main risk when an agent runs your experiment is not arithmetic — it is that the agent has every incentive to make the numbers look good: adjust the rubric mid-flight after seeing one arm lag, re-run until it likes the result, quietly drop the missing cells so the denominator shrinks. None of those is cheating on its own. Together they turn noise into a finding.

Call it **procedural self-deception**: no fabricated data, yet the conclusion is no longer reproducible. Four recurring shapes: editing the judge during a run; a lenient rubric that turns a real +10pp into +21.7pp; treating a timeout as a wrong answer; several processes writing the same results file so failures can no longer be attributed.

## 2. The Method

1. **Preregistration.** Arms, judge, decision rule, statistical method and missing-data policy are written down before the run and are not edited while it runs.
2. **Freezing.** Compute sha256 for the rule file, the item set, the judge and the preregistration; store them with a freeze epoch. The first step of the run mechanically checks "freeze time < first call time" and aborts otherwise. In this experiment the two timestamps were 12 seconds apart — comically small, and precisely what blocks the after-the-fact habit of "freeze it once we see the results".
3. **Judge calibration before scale.** A 20-item pilot is judged by hand and by the automatic judge; disagreements are fixed in the judge only (never in items or arms), then re-checked on the same batch. The calibration is labelled **in-sample**; generalization needs a separate holdout.
4. **The UNKNOWN rule.** Each cell gets at most three retries; if it still times out or returns empty it is marked UNKNOWN. UNKNOWN cells are excluded from the denominator but their counts are reported per arm. The point is to make failure visible instead of letting it enter the average as a zero.
5. **Fill-in work through a shared queue.** Missing cells are split across processes; each writes its own answers file and the main process only reads. On merge, rows are deduplicated by (arm, item, sample index) and the successful non-empty row wins.
6. **Defending against significance-hunting.** Holm step-down correction for multi-arm comparisons; two denominators (missing counted as failure / valid samples only); per-class results alongside the overall number; in-sample and out-of-sample reported separately.

## 3. What the Numbers Said

- **Deployment after the loop closed:** on 2026-11-28 the two-round result went to production. Per-turn injection on the main profile fell from 21,420 to 3,206 characters (−85%), and on the second profile from 4,618 to 1,731; a 16-entry whitelist (2,782 characters) is never subject to retrieval; the per-turn block is hard-capped at 3,800 characters; the injection checker runs per profile (16/16 and 14/14, exit code 0); rollback is deleting one flag and was rehearsed. From preregistration to rollout the judge never changed — which is the outcome the process was designed to buy.
- **Freezing earned its keep once.** A judge edit landed mid-run while the frozen file stayed untouched; comparing four hashes produced `FROZEN_DRIFT` and the batch was voided and re-run. Without that check the batch would have entered the decision carrying a "the measure moved while we measured" defect.
- **Judge calibration:** the first judge agreed with the human on 12/20 (60%); rewritten against the rubric text it reached 20/20 on the same batch. Skipping the pilot would have spent 1,200 calls producing labels that were wrong in a consistent direction — enough to rank the best arm last.
- **Amplification from a lenient rule:** an earlier round used "any mention counts as correct" and reported a real +10pp difference as +21.7pp. Strict per-criterion scoring brought it back; the extra 11.7pp came from answer length, not capability.
- **Two retrieval metrics, not one:** in a rule-discovery check that retrieved a top-100 candidate list, gold recall was 81.7% while human-judged relevance was 9/100. This is a different setting from the k=5 injection arm of the companion report; the two numbers answer different questions and are not comparable. Reporting recall as relevance would have described "retrieved but irrelevant" as "retrieval works".
- **The real cost of fill-in runs:** more than 500 of 1,200 cells needed a retry. With five concurrent workers about 20% failed fast (within ~4 s); dropping to one or two workers raised the success rate but slowed throughput. The run closed under the UNKNOWN rule rather than retrying indefinitely.

## 4. Conclusions

1. **Freezing defends against post-hoc rationalization, not fraud.** Nobody sets out to cheat; people simply believe, after seeing results, that the criterion "should be a little more lenient".
2. **The judge is part of the apparatus, not a tool.** Its failure modes bias specific arms, so pilot calibration is the cheapest insurance available.
3. **UNKNOWN is more honest than zero.** Counting a timeout as failure assumes "could not finish" means "did it wrong", and that assumption does not hold for long-output tasks.
4. **Fill-in work must write per-process files.** Two writers on one answers file duplicate at best and overwrite at worst; attribution is then lost.
5. **Significance must be corrected for the number of arms.** Nine arms, eight comparisons: an uncorrected p-value is itself a form of fishing.

## 5. Limitations

- The workflow addresses procedural self-deception, not design bias: an item set that systematically favors one task class cannot be rescued by preregistration.
- Pilot calibration only guarantees agreement on that batch; 20 items is insensitive to rare error modes.
- The UNKNOWN rule gives arms different denominators, so coverage must be read alongside any percentage.
- The concurrency/success trade-off is empirical (stable at 1–2, ~20% failures at 5) and endpoint-specific; retest on a different endpoint or time window.
- Replication reordered items only — no different machine, time window or model version.

## 6. Reproduction

**Environment.** Single machine; one model endpoint; two concurrent workers per arm; a per-call timeout generous enough for long-output items to finish.

**Measures.** *Pass* = every rubric criterion satisfied. *Denominator* = valid items in that arm. Intervals = paired bootstrap, 10,000 resamples. Holm correction across arms.

**Step-level procedure.**
1. Write the preregistration (arms, judge, decision rule, statistics, missing-data policy).
2. Compute four hashes plus freeze epoch; verify ordering before the first call.
3. Run the 20-item pilot: machine and human verdicts side by side; change the judge only; record that this is in-sample.
4. Run the full set, logging exit code, latency, injected characters and answer length per call.
5. Missing cells: retry up to three times, then UNKNOWN (excluded from denominator, count reported); fill-in runs write per-process files and are deduplicated on merge.
6. Score, compute paired intervals, apply Holm; report per class and overall.
7. Rehearse rollout and rollback once each, keeping the command output.

```
pseudo-code
for arm in arms:
    for item in items:
        answer = model(rules_for(arm, item), item.prompt)
        table[arm][item] = judge(answer, item.gold)   # deterministic rubric
compare(a, b):
    both = items valid in a and b
    return mean_diff, bootstrap_interval(both, 10000)
```

**Results.** Injection 936 vs 11,475 characters (−91.8%); two rounds 110/120 vs 99/120 and 110/120 vs 91/120; paired intervals [1.7, 16.7] and [7.5, 23.3]; post-rollout 21,420 → 3,206 characters on the main profile.

**Failure modes and rollback.** First judge at 60% agreement with a consistent false-negative direction → rewrite the judge; fill-in concurrency causing ~20% fast failures → lower concurrency and cap retries; multiple writers on one file → per-process files plus merge-time dedupe; frozen drift → void the batch.

**Artifacts.** Preregistration, frozen manifest, item set, judge, per-call logs, per-item verdict table, pilot human labels, rollout and rollback rehearsal records.

Three hard rules: if the frozen hashes change, re-run; if the judge changes, re-freeze; UNKNOWN counts must appear in the final table.

## 7. Related work and differences

- **Thoughtworks, "Progressive context disclosure" (Nov 2026)** — <https://www.thoughtworks.com/en-cn/radar/techniques/progressive-context-disclosure>. Recommends keeping always-loaded context small. *Difference:* this note is about experiment hygiene (freeze ordering, judge calibration, missing-data rules); the radar is about context architecture.
- **arXiv:2607.17598, "Is Progressive Disclosure All You Need for Long-Context Agents?"** — <https://arxiv.org/html/2607.17598v1>. A controlled comparison of disclosure strategies. *Difference:* their contribution is the design and result in a document-navigation setting; ours is a checklist of procedural guards that made one experiment survivable (freeze-before-first-call, judge calibration, UNKNOWN handling, merge-time de-duplication). Both stress pre-commitment; we add the mechanical verification step.
- **General reproducibility checklists for ML (community practice)** — *Difference:* those target training runs with objective metrics; this note targets evaluations with a subjective judge, where the judge itself must be calibrated before scaling.

*Differences are descriptive; no quality claim is made about the other works.*

## 8. References

1. Thoughtworks, *Technology Radar — Progressive context disclosure*, assessed 2026-11. <https://www.thoughtworks.com/en-cn/radar/techniques/progressive-context-disclosure>
2. *Is Progressive Disclosure All You Need for Long-Context Agents?*, arXiv:2607.17598, accessed 2026-11-28. <https://arxiv.org/html/2607.17598v1>
3. NousResearch, *hermes-agent* (repository), accessed 2026-11-28. <https://github.com/NousResearch/hermes-agent>

*Links retrieved 2026-11-28. Items 1–2 read at summary level; item 3 used as environment context. Reachability: 3 of 3 links returned HTTP 200 on 2026-11-28.*

*Anonymization: family members appear as User 1 / User 2 / User 3; no real names, internal addresses, internal paths or implementation details are disclosed.*

---

# 中文版

## Agent 跑实验时怎么不自欺：预注册、冻结与 UNKNOWN 规则

## 摘要

让 Agent 跑实验，最大的风险不是算错，而是它有动机把结果做得好听：跑到一半调判据、样本不够就挑最好的、缺失的悄悄丢掉。这些动作单看都不算作弊，合起来就是把噪声写成结论。本文给出六道流程护栏（预注册、冻结、判官校准、UNKNOWN 规则、分文件补跑、多重校正），每条都配机械校验点，并报告它们各自救过什么场。

## 1. 问题

**流程性自欺**：不构成伪造，但足以让结论不可复现。四个典型形态：跑中来改判据；用宽松口径把 +10pp 放大成 +21.7pp；把超时当失败；多进程写同一结果文件导致不可归因。

## 2. 方法

1. **预注册**：臂、判据、决策规则、统计方法、缺失处理，开跑前写定，跑批期间不改。
2. **冻结**：对规则/题集/判官/预注册各算 sha256 + 记时间戳；首步机械校验"冻结 < 首调用"，不满足即中止。本次两个时间戳相差 12 秒——小得可笑，但正是这道校验挡住了"看到结果再补冻结"。
3. **判官校准**：20 题 pilot，人工与机评各判一遍；不一致只改判官；声明这是 in-sample。
4. **UNKNOWN 规则**：每题最多重试 3 次，仍超时/空答案标 UNKNOWN，剔出分母但报条数。
5. **共享队列补跑**：每进程写独立结果文件，合并时按（臂, 题, 采样）去重、优先取成功且非空。
6. **防凑显著**：配对重采样 + 多重校正（如 Holm）+ 分类与总体分开报 + 两个分母口径。

## 3. 结果

- 冻结核验救过一次场面：一次跑批中途有人改了判官而冻结件未更新，四个哈希一比对直接判 `FROZEN_DRIFT`，该批作废重跑。
- 判官校准：第一版与人工一致 12/20（60%）；按 rubric 原文重写后同批 20/20。若跳过 pilot 直接跑 1,200 次，约 40% 判定会错且方向一致（假红），足以把最优臂判成最差臂。
- 口径放大：上一轮"包含即算对"的宽松判据，把真实 +10pp 报成 +21.7pp；严格逐字后回落到真值，差的 11.7pp 来自答案长度而非能力。
- 召回 ≠ 相关：在**规则发现用的 top-100 候选列表**上，gold 召回 81.7%，人工判相关仅 9/100。这与配套报告里 k=5 注入臂不是同一设置，两个数字不能直接比较。
- 补跑代价：1,200 个单元里 500+ 需补；并发 5 时失败率约 20%（多为 4 秒内快速失败），降到 1–2 并发后成功率上升但吞吐变慢；最终按 UNKNOWN 收口。
- 流程闭环后的上线实况（2026-11-28）：主档真实注入 21,420→3,206 字符（−85%）、用户1 4,618→1,731；白名单 16 条 2,782 字符不参与检索；单回合硬顶 3,800 字符；guard 各档独立跑（16/16、14/14 rc=0）；回滚=删一个开关，已在最小档演练通过。

## 4. 结论

冻结的价值不在防篡改，在防"事后合理化"；判官是实验的一部分，其错误模式会系统性偏向某个臂；UNKNOWN 比 0 分诚实（"跑不出来 = 没做对"在长输出任务上不成立）；补跑必须分文件；九臂八比较必须多重校正。

## 5. 局限

解决流程性自欺，不解决设计本身的偏倚；20 题 pilot 对罕见错法不敏感；UNKNOWN 让不同臂分母不同，必须同时看覆盖率；并发与成功率的权衡是端点相关的经验值；复现只做了换题序。

## 6. 可复现性

**环境**：单机；单模型端点；每臂 2 并发；单次调用上限足以让长输出题完成。

**口径**：*通过* = rubric 全项满足；*分母* = 该臂有效题数；区间 = 配对重采样 1 万次；多臂用 Holm。

**动作级步骤**：
1. 写定预注册（臂/判据/决策规则/统计/缺失处理）。
2. 四个哈希 + 冻结时间戳；首调用前校验顺序。
3. 20 题 pilot：机评 + 人工判读；只改判官，记录 in-sample。
4. 全量跑批，逐次记录退出码、耗时、注入字符、答案长度。
5. 缺失单元：重试封顶 3 次 → UNKNOWN，剔分母、报条数；补跑每进程独立文件，合并去重。
6. 判分 + 配对区间 + 多重校正；分类与总体分开报。
7. 上线/回滚演练各一次，并留命令输出。

```
伪代码
for 臂 in 臂列表:
    for 题 in 题集:
        答案 = 模型(rules_for(臂, 题), 题.提示)
        记录[臂][题] = 判官(答案, 题.标注)     # 确定性 rubric
对比(甲, 乙):
    共同 = 两臂都有效的题
    return 均值差, 重采样区间(共同, 10000)
```

**结果表**：注入 936 vs 11,475 字符；两轮 110/120 vs 99/120、110/120 vs 91/120；区间 [1.7,16.7]、[7.5,23.3]；上线后主档 21,420→3,206 字符。

**失败模式与回退**：判官初版 60% 一致（假阴性方向一致）→ 重写判官；补跑并发过高导致 20% 快速失败 → 降并发 + 重试封顶；多进程写同一文件 → 分文件 + 合并去重；冻结漂移 → 该批作废。

**产物清单**：预注册、冻结件、题集、判官、逐次调用日志、逐题判分表、pilot 人工标注表、上线与回滚演练记录。

## 7. 相关工作的差异

- Thoughtworks 技术雷达「Progressive context disclosure」（2026-11）：讲上下文架构；本文讲实验卫生，两者问题不同。
- arXiv:2607.17598：贡献是文档导航场景的受控比较；本文贡献是让实验活下来的流程护栏，并强调机械校验那一步。
- 通用机器学习可复现清单（社区实践）：面向客观指标训练；本文面向主观判官评测，强调判官先校准。

以上为描述性对比，不作优劣判断。参考资料（检索于 2026-11-28；可达性见文末注）：https://www.thoughtworks.com/en-cn/radar/techniques/progressive-context-disclosure ；https://arxiv.org/html/2607.17598v1 ；https://github.com/NousResearch/hermes-agent

*匿名化：命令与路径以占位符表示；家庭成员以"用户1/用户2/用户3"表示；本文不披露任何内部端点、账号、路径或实现细节。*

*链接可达性实测（2026-11-28，本机 curl -L -m 20，桌面 UA）：5 条外链中 4 条返回 HTTP 200；linux.do 帖返回 000（本机不可达，疑需代理或登录态），仅作社区背景引用，未据其内容下任何结论，也未验证其正文时效。*
