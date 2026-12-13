# Design & Code Review Capability Playbook — public reading edition

**v2.5 · 2026-12-08** ｜ [中文版 ↓](#方案设计与代码审查能力构建手册公开阅读版) ｜ English chapters: [`en/`](en/00-overview.md)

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

# 方案设计与代码审查能力构建手册（公开阅读版）

**v2.5 · 2026-12-08**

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

**版本**：v2.5 / 2026-12-08 ｜ **维护**：能力手册维护人（每季度复核第 09 章链接与第 10 章缺陷状态）
