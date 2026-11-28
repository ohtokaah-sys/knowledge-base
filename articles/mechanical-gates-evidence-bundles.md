# [Field report] Mechanical gates, evidence bundles and breakpoints in a long-running agent workflow

## TL;DR

Five failure modes dominate long-running agent work, and none of them is "the model is not smart enough": acting without authorization, claiming completion without evidence, losing progress on restart, gates misfiring on legitimate work, and scanner noise. We instrumented one deployment with four layers of mechanical enforcement and ran it for three months; the quantitative baseline below is the last 28 days (968 cards): a same-class review-bounce rate of **2.0% (19/968 cards)**, restart loss cut from a full 30–60 minute round to **one sub-step**, and two static scanners on the same directory differing by a factor of twenty in false-positive rate (**98.8% vs 5.3%**); they are different checkers (a bespoke comment scanner and a mature linter), so the comparison is about false-positive cost, not equal detectors. The most useful artefact turned out to be the cheapest: a four-line evidence bundle attached to every completed task.

## 1. Problem

An agent that runs unattended fails predictably. It asks permission by assumption; it reports success without proof; it loses state when the host restarts; and when a guard misfires, the human starts routing around the guard, after which the guard no longer protects anything.

Five failure modes, each with a different cost profile:

| Failure | Observable form | Cost |
|---|---|---|
| Unauthorized action | A question about row counts is answered by editing a config file | irreversible |
| Conclusion without evidence | "Fixed and verified" with no command, no log | review becomes theatre |
| Restart loses progress | A 40-minute batch restarts from zero | 30–60 min per event |
| Gate misfire | A read-only probe classified as a restart | minutes per event, plus trust |
| Scanner noise | 335 findings, 4 real | the team disables the scanner |

## 2. Method

Four layers, each with an independent enforcer rather than relying on the agent's discipline.

**L1 action gate.** Each tool call is classified by intent (read / write artefact / delete / configure / restart / credential / schedule), and the per-turn authorization scope is extracted from the user message. Calls outside scope are blocked and logged as structured records containing mode, scope, verdict and evidence.

**L2 cost gate.** Cumulative spend per task is free below a fixed small threshold; above it, the agent must present an estimate and obtain authorization. The accounting reads real token usage, not the agent's self-report.

**L3 acceptance gate.** Conclusion-type tasks must carry a finite acceptance checklist, each item with a runnable command and an expected output. The checklist is frozen and hashed at review time; afterwards it may not be edited. Reviewers judge item by item.

**L4 evidence and breakpoints.** A completed task must attach four items: checker command with exit code, diff path, log path, and the gate's own decision. The task body must also declare a breakpoint protocol, with a one-line resume marker written after each sub-step.

## 3. Results

**28-day baseline.** Same-class review bounce: 19/968 cards = **2.0%**; 46 review bounces total. Gate blocks: authorization 112, credential 10, self-check 12, cost 1.

**Breakpoints.** Loss after a restart fell from a full 30–60 minute round to ≤1 sub-step, measured as 1–5 minutes to resume. The cost is one comment line per sub-step.

**Scanner false positives.**

| Checker | Findings | Confirmed real | False-positive rate |
|---|---|---|---|
| Boundary/dependency scanner, flat script directory (412 files) | 0 | 0 | n/a (no layering exists there) |
| Comment/slop scanner | 335 | 4 | **98.8%** |
| Mature linter (unused imports + dead code), same file snapshot | 114 | 108 | **5.3%** |

**Context budget as a gate (deployed 2026-11-28).** The same enforcement idea was applied to how much text enters the prompt: a frozen whitelist that never competes with retrieval, a retrieval budget of 554 characters per turn (551 observed in the real turn), and a hard ceiling of 3,800 characters for the whole block. The primary profile moved from 21,420 to **3,206 characters (−85%)**; a second user profile from 4,618 to **1,731**; two small profiles (198 characters) retained full text because retrieval has nothing to select from. Per-profile injection checkers passed 16/16 and 14/14 assertions with exit code 0. Rollback is the removal of a single flag and was rehearsed rather than documented.

## 4. Discussion

1. **Gates need direction awareness.** Read-only probes were blocked twice: a service-status query and a process query were classified as a restart; reading a configuration file was classified as a configuration change. Keyword matching catches most dangerous actions, but the false blocks are what destroy trust.
2. **The evidence bundle has the best cost/benefit ratio.** Four lines, seconds to write, and review changes from reading a narrative to running the commands the agent already ran.
3. **Breakpoint cost is overestimated.** One comment per sub-step versus restarting a 40-minute round.
4. **Measure a scanner's false-positive rate before rolling it out.** A checker with 98.8% false positives trains the team to ignore alerts; the same directory with a mature rule set dropped to 5.3%, so the problem is usually the rule set, not scanning itself.
5. **Every bounce must land on a rule, a refactor or a test.** Fixing the instance without fixing the rule guarantees the same bounce next week.

## 5. Limitations

- Single workstation, single operator, three-month pilot. The 2.0% baseline is over 968 cards and should be re-measured before extrapolation.
- The two false-positive rates come from different rule sets; the comparison indicts one custom scanner, not custom scanners in general.
- A boundary check returning zero findings may mean the rules are too coarse rather than the code being clean.
- Breakpoint benefit depends on cutting sub-steps at the right granularity; cut too coarsely and nothing is saved.
- The context-budget numbers come from one deployment with a small number of profiles.

## 6. Reproducibility

**Environment.** One Linux host; a self-hosted agent runtime; gates implemented as pre-call hooks plus completion-time checks; logs in JSONL; task board with per-task metadata; three-month observation window.

**Variables and conventions.** *Bounce rate* = tasks returned for the same class of defect ÷ tasks reviewed, counted per card. *Injected characters* = characters contributed to the prompt by the rule block, counted before submission. *False-positive rate* = findings judged non-actionable by a human reviewer ÷ total findings, on a frozen file snapshot.

**Procedure (action level).**
1. Freeze a file snapshot for scanner evaluation; run both checkers against the same snapshot.
2. Have a human adjudicate every finding as real or false positive; report the rate with numerator and denominator.
3. Turn on the action gate in log-only mode; collect blocked-call records for at least a week; classify each block as correct or misfire.
4. Add the evidence bundle as a completion condition; reject completions missing any of the four items.
5. Add the breakpoint protocol to every task body; measure resume time after a forced restart.
6. Compare bounce rate before and after, per card class.

```
pseudo-code
gate(call, turn_scope):
    intent = classify(call)                 # read / write / delete / config / restart / ...
    return ALLOW if intent in turn_scope else BLOCK(log=True)

evidence_ok(result):
    return all_present(result, ["checker_rc", "diff_path", "log_path", "gate_verdict"])

bounce_rate(cards):
    return count(card for card in cards if returned_same_class(card)) / len(cards)
```

**Results table.** See §3: bounce 19/968; blocks 112/10/12/1; scanner FP 98.8% (335 findings) and 5.3% (114 findings); context budget 21,420→3,206 characters on the primary profile.

**Failure modes and rollback.** Two gates produced false blocks (read-only probes classified as restart or config change); the remedy was to revert the gate to log-only, fix the classification, then re-enable — not to bypass it. Scanner rollout was reverted after the false-positive measurement. Breakpoint markers can go stale; they are advisory and are checked by the reviewer, not enforced mechanically.

**Artefacts.** Gate decision log; per-task evidence bundles; the frozen file snapshot used for scanner evaluation; the human adjudication sheet; monthly metrics output.

## 7. Related work and differences

- **WeAgile interview with Lauren Tan (29 Sept 2026)** — <https://weagile.io/2026/09/29/lauren-tan-ai-agent-verification-delegation/>. Describes delegating verification to tooling: feature maps, compiler and static-analysis checks, evaluations for skills. *Difference:* the interview argues where checks belong; we report measured false-positive rates for two scanners on the same snapshot and a completion-time evidence requirement. Both are about verification; ours is quantitative and narrower.
- **Thoughtworks Technology Radar, "Progressive context disclosure" (Nov 2026)** — <https://www.thoughtworks.com/en-cn/radar/techniques/progressive-context-disclosure>. Frames keeping always-loaded context small as an adopted practice. *Difference:* our context-budget work treats injection size as an enforced ceiling with a rollback switch and reports per-profile numbers; the radar offers the practice, not the measurement.
- **Self-hosted agent runtime (public repository and community threads)** — <https://github.com/NousResearch/hermes-agent>. Provides the execution environment. *Difference:* we contribute operational measurements from one deployment, not runtime features.

*Differences are descriptive. Where another project's internals are not public, no claim is made about them.*

## References

1. WeAgile, *Lauren Tan on AI agent verification and delegation*, 29 Sept 2026. <https://weagile.io/2026/09/29/lauren-tan-ai-agent-verification-delegation/>
2. Thoughtworks, *Technology Radar — Progressive context disclosure*, assessed 2026-11. <https://www.thoughtworks.com/en-cn/radar/techniques/progressive-context-disclosure>
3. NousResearch, *hermes-agent* (repository), accessed 2026-11-28. <https://github.com/NousResearch/hermes-agent>

*Links retrieved 2026-11-28; items 1–2 read in full, item 3 used as environment context. Reachability: 3 of 3 links returned HTTP 200 on 2026-11-28.*

---

# 中文版

## 摘要

长期无人值守的 Agent 有五类固定失效：未授权就动手、结论没有证据、重启丢进度、门禁误拦正常操作、扫描器噪声淹没真问题。我们在一个部署上加了四层机械执法，运行三个月；下面的量化基线取最近 28 天（968 张卡）：同类退回率 **2.0%（19/968 张卡）**，重启损失从整轮 30–60 分钟降到 **≤1 个子步骤**，同一目录下两个静态扫描器的误报率相差二十倍（**98.8% vs 5.3%**）——两者检测对象不同（自研注释扫描器 vs 成熟 linter），比较的是误报成本，不是同一把尺子。最后发现最有用的是最便宜的那件：每个完成任务附四行证据包。

## 1. 问题

无人值守的 Agent 失效方式很固定，而且都不是"模型不够聪明"。

| 失效 | 表现 | 代价 |
|---|---|---|
| 未授权就动手 | 问一句"这个表多少行"，顺手把配置改了 | 不可逆 |
| 结论没证据 | 卡上写"已修复并验证"，没有命令、没有日志 | 复核变成走过场 |
| 重启丢进度 | 40 分钟的一轮从头再来 | 每次 30–60 分钟 |
| 门禁误拦 | 只读查询被判成"重启服务" | 每次几分钟 + 信任损耗 |
| 扫描器噪声 | 报 335 条，真问题 4 条 | 团队直接关掉扫描器 |

## 2. 方法

四层，每层有独立执法者，不靠 Agent 自觉。

**L1 动作闸**：工具调用按意图分类（读/写产物/删/改配置/重启/凭据/定时任务），每回合从用户消息里抽授权范围，超出即拦，并把 mode、scope、判定、依据写成结构化记录。

**L2 费用闸**：单任务累计支出小阈值内免报，超出必须先给估算再拿授权；计数读真实 token 用量，不读 Agent 自述。

**L3 结论闸**：结论型任务必须带有限条验收清单，每条含可执行命令与期望输出；复核时清单冻结并算哈希，之后不许增删改。

**L4 证据包 + 断点**：完成任务必须附四件（检查器命令与退出码、diff 路径、日志路径、门禁决定）；任务正文必须声明断点协议，每个子步骤后落一行 resume 标记。

## 3. 结果

**28 天基线**：同类退回 19/968 卡 = **2.0%**；复核退回 46 次。拦截分布：授权 112、凭据 10、自检 12、费用 1。

**断点**：重启后损失从整轮 30–60 分钟降到 ≤1 个子步骤（实测恢复 1–5 分钟），代价是每步一行注释。

**扫描器误报**：

| 检查器 | 命中 | 确认真实 | 误报率 |
|---|---|---|---|
| 边界/依赖扫描（扁平目录，412 文件） | 0 | 0 | 不适用（该目录无分层） |
| 注释/slop 扫描 | 335 | 4 | **98.8%** |
| 成熟 linter（未使用导入 + 死代码，同一快照） | 114 | 108 | **5.3%** |

**上下文预算作为门禁（2026-11-28 上线）**：常驻白名单不参与检索竞争，检索段单回合预算 554 字符（实测 551），整块硬顶 3,800 字符。主用户 21,420→**3,206 字符（−85%）**；用户1 4,618→**1,731**；用户2、用户3 各 198 字符，语料太小保留全文。各档注入检查器 16/16、14/14 断言 rc=0；回滚＝移除单个开关，做过演练。

## 4. 讨论

1. **门禁要方向感知**：只读查询被误拦过两次（服务状态、进程查询被判成重启；读配置被判成改配置）。关键词能挡住多数危险动作，但误拦会毁掉信任。
2. **证据包性价比最高**：四行、几秒钟，复核从"读叙述"变成"跑命令"。
3. **断点成本被高估**：每步一行注释，换回的是重启不等于重跑。
4. **扫描器先测误报率**：98.8% 误报的检查器上线等于教人忽略告警；同目录换成熟规则集降到 5.3%，说明问题在规则集。
5. **每条退回必须落在规则/重构/测试之一**：只修实例，下周同一类还会回来。

## 5. 局限

- 单机、单人、三个月试点；2.0% 基线来自 968 张卡，外推需重测。
- 98.8% 与 5.3% 不是同一批规则：前者是自研扫描器，后者是成熟工具链。该对比只能说明"这一把自研检查器不可用"。
- 边界检查 0 命中，也可能是规则太粗，不等于代码干净。
- 断点收益取决于子步骤切得是否合理。
- 上下文预算数据来自单一部署、少量 profile。

## 6. 可复现性

**环境**：单台 Linux 主机；自托管 Agent 运行时；门禁实现为调用前钩子 + 完成时校验；日志为 JSONL；任务板按卡存元数据；观察窗三个月。

**变量与口径**：*退回率* = 同类缺陷被退回的卡 ÷ 复核卡数；*注入字符* = 规则块贡献给提示的字符数（提交前计）；*误报率* = 人工判为不可执行的命中 ÷ 总命中，文件快照固定。

**动作级步骤**：
1. 冻结文件快照，两个检查器跑同一份快照。
2. 人工逐条判真/假，给误报率（分子分母都写）。
3. 动作闸先开"只记录"模式跑一周，逐条判"该拦/误拦"。
4. 把证据包设为完成条件，缺四件之一即打回。
5. 每个任务正文加断点协议；强制重启一次，量恢复时间。
6. 对比前后退回率（按卡类）。

```
伪代码
gate(调用, 本回合授权范围):
    意图 = 分类(调用)              # 读/写/删/改配置/重启/...
    return 放行 if 意图 in 授权范围 else 拦截(写日志=True)

证据齐全(结果):
    return 四项齐备(结果, ["检查器rc","diff路径","日志路径","门禁判定"])

退回率(卡集合):
    return 同类被打回的卡数 / 卡集合大小
```

**结果表**：见 §3（退回 19/968；拦截 112/10/12/1；误报 98.8% 与 5.3%；上下文预算 21,420→3,206）。

**失效模式与回滚**：两次门禁误拦（只读被判重启/改配置）的处置是把闸退回"只记录"、修分类、再开——不是绕过。扫描器在误报测量后回滚。断点标记可能过期，属提示性质，由复核人检查，不做机械强制。

**产物清单**：门禁决策日志、每张卡的证据包、用于扫描评估的冻结快照、人工判定表、月度指标输出。

## 7. 相关工作与差异

- **WeAgile 对 Lauren Tan 的访谈（2026-09-29）**：主张把验证交给工具（特性地图、编译器与静态分析、skill 评测）。*差异*：访谈讨论"检查该放在哪"，我们报告同一快照下两个扫描器的实测误报率与完成时证据要求；两者互补，我们更窄更定量。
- **Thoughtworks 技术雷达「Progressive context disclosure」（2026-11）**：把"常驻上下文保持精简"列为已采纳实践。*差异*：我们把注入体积做成带硬顶与回滚开关的强制项，并给出各用户档实测；雷达提供实践主张，不含测量。
- **自托管 Agent 运行时（公开仓库与社区讨论）**：提供执行环境。*差异*：我们贡献的是单一部署的运维测量，不是运行时功能。

*以上为描述性差异，不作评价；对方内部实现未公开处不作判断。*

## 参考文献

1. WeAgile，《Lauren Tan on AI agent verification and delegation》，2026-09-29。<https://weagile.io/2026/09/29/lauren-tan-ai-agent-verification-delegation/>
2. Thoughtworks，《Technology Radar — Progressive context disclosure》，2026-11 评估。<https://www.thoughtworks.com/en-cn/radar/techniques/progressive-context-disclosure>
3. NousResearch，《hermes-agent》仓库，访问于 2026-11-28。<https://github.com/NousResearch/hermes-agent>

*链接于 2026-11-28 核对；第 1–2 项完整阅读，第 3 项作环境背景。*

---

*匿名化：家庭成员以"用户1/用户2/用户3"表示；文中不含真名、内网地址、内部路径或实现细节。*
