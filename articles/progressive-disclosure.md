# Progressive Disclosure — How we shrunk our system prompt from 239KB to 34KB (97.5% cache-hit)

> LLMs silently drop constraints. No error, no warning. The agent just behaves wrong, and you discover it days later. Here's how we fixed it.

---

## TL;DR

After a few months, our Hermes Agent's system prompt grew to **239KB** (SOUL 103K + MEMORY 61K + USER 75K). DeepSeek bills hit ¥100/day during development spikes — cache-miss costs 120× more than cache-hit.

We built a three-layer progressive disclosure system that achieved **86% reduction** (239KB → 34KB) with **zero constraint loss**. LLM generates the summary. A mechanical grep validates it. They are never the same agent.

- **Upstream Issue**: [#64103](https://github.com/NousResearch/hermes-agent/issues/64103)
- **Open-source repo**: [ohtokaah-sys/hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure)

---

## 1. The problem

Long-running AI agents accumulate context. System instructions, memory records, user profiles — they grow without bound. After several months, our setup hit 239KB. Every API call carried this payload. Most of it was irrelevant to the current turn, and the LLM didn't need all of it.

"Just summarize with an LLM" seems like the obvious answer. But LLMs have a critical failure mode with instruction compression: **they silently drop constraints**. No error is raised. The agent just starts behaving slightly wrong — skipping a safety rule, forgetting a context preference — and you might not notice for days.

We needed: compression that preserves 100% of must-have constraints, with a mechanical guarantee, not a statistical hope.

## 2. The architecture

```
System Prompt (34KB — 86% reduction)
├── SOUL.md compressed (7.3KB)   — Manually curated, rules grouped, examples stripped
├── MEMORY summary (22KB)         — LLM-generated, mechanical Guard enforced
└── USER summary (4.6KB)          — LLM-generated, YAML constraint validation
```

Three layers, three different strategies:

| Layer | Size | Generator | Validator |
|------|:--:|------|------|
| SOUL | 7.3KB | Human | Human |
| MEMORY | 22KB | LLM | Mechanical grep (55 constraints) |
| USER | 4.6KB | LLM | YAML schema check |

## 3. The innovation: Governance Decay Guard

The key insight: the LLM generates, but it doesn't validate. A separate mechanical process does.

After every LLM summary generation, a bash script runs `grep` against 55 must-have constraints. Any constraint absent from the generated summary is appended back. The enforcer and the violator are never the same agent — so errors don't compound silently.

```
LLM summary → grep 55 constraints → missing? append → deliver
                    ↑
              Governance Decay Guard
```

## 4. Results

| Metric | Before | After |
|------|:--:|:--:|
| System prompt size | 239KB | 34KB |
| Cache-hit rate | ~80% | 97.5–98% |
| Daily API cost (peak) | ¥100/day | ~¥20/day |
| Constraints correctly compressed by LLM | — | 94% |
| Caught by mechanical Guard | — | 6% |
| Combined constraint preservation | — | **100%** |
| Stale/missing summary | — | auto-fallback to full version |

The 6% caught by the Guard are critical — those are the constraints the LLM silently dropped. Without the Guard, they'd be gone forever.

## 5. Fail-safes

- **Fail open, never silent**: if a summary is stale or missing, the system falls back to the full version. The user might see a slower response; they will never see wrong behavior.
- **No LLM validates LLM**: the Guard is mechanical (`grep` / `diff`), not another LLM call. Zero hallucination risk.
- **Stateless check**: the Guard runs on the output file, not in-process. Works regardless of how the summary was generated.

## 6. What we open-sourced

The full implementation is at [hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure):

- Architecture documentation (bilingual)
- Design principles + 5-step adaptation guide
- Core code patches (prompt_builder, memory_tool, system_prompt)
- Guard scripts + constraint templates
- SOUL compressed edition example

## 7. Upstream question

Progressive disclosure is a hard requirement for any long-running agent — every agent that accumulates context will eventually hit this scaling wall. The core pattern is simple (prefer compressed injection, mechanical guard, stale fallback) but requires deep changes to the injection path.

An installable plugin — where users only write constraint files and the framework handles compression/validation/fallback — would make this accessible to the whole community.

---

## References

- [Upstream Issue #64103](https://github.com/NousResearch/hermes-agent/issues/64103)
- [ohtokaah-sys/hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure)

---

*Privacy: specific names and identifiers removed.*

---

# 渐进式披露 — 系统提示从 239KB 压缩到 34KB 的实战记录（97.5% 缓存命中）

> LLM 会悄悄丢掉约束。不报错。Agent 只是行为错了，几天后才发现。我们是怎么修好的。

---

## TL;DR

Hermes Agent 跑了几个月后，系统提示膨胀到了 **239KB**（SOUL 103K + MEMORY 61K + USER 75K）。DeepSeek 账单在开发日冲到 ¥100/天——cache-miss 的代价是 cache-hit 的 120 倍。

我们做了一套三层渐进式披露系统，实现 **86% 压缩**（239KB→34KB），**零约束丢失**。LLM 生成摘要，机械 grep 校验。两者永远不是同一个 Agent。

- **上游 Issue**：[#64103](https://github.com/NousResearch/hermes-agent/issues/64103)
- **开源仓库**：[ohtokaah-sys/hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure)

---

## 1. 问题

长期运行的 AI Agent 会积累上下文。系统指令、记忆记录、用户画像——只增不减。几个月后，我们的系统提示达到了 239KB。每次 API 调用都携带这份数据。大部分跟当前轮次无关，LLM 也并不需要。

"用 LLM 摘要压缩"是直觉方案。但 LLM 在指令压缩上有一个致命问题：**它会悄悄丢掉约束**。不报错。Agent 只是开始行为偏差——跳过一个安全规则、忘掉一条上下文偏好——你可能几天后才察觉。

我们需要的是：**100% 保留必要约束的压缩，带机械保证，而非统计概率。**

## 2. 架构

```
System Prompt (34KB — 减少 86%)
├── SOUL.md 压缩版 (7.3KB)  — 人工维护，规则归类，案例剥离
├── MEMORY 摘要 (22KB)       — LLM 生成，机械 Guard 兜底
└── USER 摘要 (4.6KB)        — LLM 生成，YAML 约束校验
```

三层，三种策略：

| 层 | 大小 | 生成者 | 校验者 |
|------|:--:|------|------|
| SOUL | 7.3KB | 人工 | 人工 |
| MEMORY | 22KB | LLM | 机械 grep（55 条约束） |
| USER | 4.6KB | LLM | YAML schema 检查 |

## 3. 创新：Governance Decay Guard（治理退行守卫）

核心洞察：LLM 管生成，但不能管校验。校验是独立机械过程。

每次 LLM 生成摘要后，bash 脚本对 55 条必须保留的约束做 grep。摘要中缺失的任何约束直接被追加回去。执行者和审计者永远不是同一个 Agent——错误不会静默叠加。

```
LLM 摘要 → grep 55 条约束 → 缺失？追加 → 交付
                    ↑
              治理退行守卫
```

## 4. 结果

| 指标 | 前 | 后 |
|------|:--:|:--:|
| 系统提示大小 | 239KB | 34KB |
| 缓存命中率 | ~80% | 97.5–98% |
| 日 API 费用（峰值） | ¥100/天 | ~¥20/天 |
| LLM 正确压缩的约束 | — | 94% |
| 机械 Guard 捕获的遗漏 | — | 6% |
| 综合约束保留率 | — | **100%** |

Guard 捕获的那 6% 是关键——那些是 LLM 悄悄丢掉的约束。没有 Guard，它们就永远消失了。

## 5. 安全机制

- **宽进严出，永不清默**：摘要过期或缺失→自动回退到完整版。用户可能看到较慢的回复，但绝不会看到错误行为。
- **LLM 不校验 LLM**：Guard 是机械的（`grep`/`diff`），不是另一个 LLM 调用。零幻觉风险。
- **无状态检查**：Guard 作用于输出文件，不在进程内。无论摘要如何生成，都能生效。

## 6. 开源内容

完整实现见 [hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure)：

- 架构文档（双语版）
- 设计原则 + 五步适配指南
- 核心代码补丁（prompt_builder、memory_tool、system_prompt）
- Guard 脚本 + 约束模板
- SOUL 压缩版示例

## 7. 上游问题

渐进式披露是任何长期运行 Agent 的硬需求——每个积累上下文的 Agent 最终都会撞到这面墙。核心模式很简单（优先压缩注入、机械 Guard、过期回退），但需要在注入路径上做深层改动。

如果能做成可安装插件——用户只写约束文件，框架处理压缩/校验/回退——对社区的价值会大得多。

---

## 参考

- [上游 Issue #64103](https://github.com/NousResearch/hermes-agent/issues/64103)
- [ohtokaah-sys/hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure)

---

*隐私声明：具体名称和标识符已移除。*
