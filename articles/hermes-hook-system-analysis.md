# Hermes Agent Hook System Analysis: first-wins gotcha, 23-hook audit, and what we built to work around it

> A plugin deployed but never fired. Six months later we finally figured out why. The docs had the answer — we just missed it.

---

## TL;DR

`transform_llm_output` is one of three Hermes hooks with first-wins semantics (alongside `transform_tool_result` and `transform_terminal_output`). The rule: the first plugin to return a non-empty string wins. Subsequent plugins are silently skipped. The docs mention this — but it's easy to overlook, and the framework gives you zero diagnostic when you get it wrong.

We had 7 plugins on this hook. 6 never executed. This is what we learned, how we audited all 23 hooks, and the orchestrator pattern we built to route around the limitation.

- **Upstream Issue**: [#64714](https://github.com/NousResearch/hermes-agent/issues/64714)
- **Our fix**: output-orchestrator (52 tests, ~17ms)

---

## 1. Discovery

We built a simple output guard plugin: scan AI responses for keywords like `max_token`, `truncat` — if found, append a warning that the context window was truncated.

Deployed it. It never fired.

After extensive debugging, we traced the root cause to `turn_finalizer.py:342-357`:

```python
# First hook to return a string wins; None/empty return leaves text unchanged.
for _hook_result in _transform_results:
    if isinstance(_hook_result, str) and _hook_result:
        final_response = _hook_result
        break  # ← first non-empty str → stop iterating
```

Another plugin, registered earlier in the scan order, always returned `response_text` — even when it had nothing to append. Under first-wins, `return text` is indistinguishable from "I own this hook now."

(Later we found that `hooks.md` does mention first-wins. We just missed it. This pattern — "the docs technically say it but you won't notice until it bites you" — is exactly why we're writing this up.)

## 2. Impact

| Metric | Value |
|------|:--:|
| Plugins registered on `transform_llm_output` | 7 |
| Plugins actually executing | 1 |
| Plugins silently skipped | 6 |
| Affected functionality | keyword warnings, context injection, anchor verification, media injection, etc. |

## 3. Root cause: three intents, one hook

The plugins on `transform_llm_output` fall into three categories:

| Intent | Pattern | Example | Risk |
|------|------|------|:--:|
| **Observe** (don't modify) | `return None` | safety marker scan | ✅ Safe |
| **Append** (add content) | `return text + suffix` | keyword warnings, context reminders | 🔴 Always non-empty → blocks all others |
| **Replace** (rewrite) | `return new_text` | style transforms | ⚠️ Mutually exclusive by design |

The "append" pattern is the trap. Your instinct says "I didn't modify it, so returning the original is harmless." Under first-wins, it's indistinguishable from monopolizing the hook.

## 4. Full 23-hook audit

After fixing `transform_llm_output`, we audited all 23 Plugin Hooks.

### 4.1 By return semantics

| Semantics | Count | Representative hooks | Notes |
|------|:--:|------|------|
| **first-wins** | 3 | `transform_llm_output`, `transform_tool_result`, `transform_terminal_output` | First non-empty str wins, `break` skips rest |
| **fire-all** | 15 | `post_tool_call`, `on_session_*`, etc. | All execute, returns ignored |
| **block** | 2 | `pre_tool_call`, `pre_gateway_dispatch` | `{"action":"block"}` stops execution |
| **context inject** | 1 | `pre_llm_call` | `{"context":"..."}` injects text |
| **special** | 2 | `pre_verify`, `pre_api_request` | Individual behaviors |

### 4.2 Unverified observations

The following are architectural observations from reading source — not production-confirmed:

- **fire-all hooks**: no error signaling mechanism; no execution order guarantee
- **block hooks**: no priority between multiple blockers
- **context injection**: ordering affects final context; no dedup

## 5. Our solution: output-orchestrator

We built a single orchestrator plugin — the **only** plugin on `transform_llm_output` — that internally runs 9 phases in a state machine. No first-wins competition because there's only one plugin.

```
RAW → p00_shared → RAW → p03_safety → SAFETY_CHECKED
     → p02_tier → TIERED → p01_keywords → KEYWORDS_OK
     → p04_reflection → KEYWORDS_OK
     → p06a_media → MEDIA_INJECTED → p05_context → MEDIA_INJECTED
     → p06b_reshoot → MEDIA_INJECTED → p07_anchor → ANCHORED
```

| Metric | Value |
|------|:--:|
| Phases | 9 |
| Tests | 52/52 |
| Latency | ~17ms (no API), worst 3s (timeout) |
| Old plugins retired | 4 |

This is a workaround, not a community solution. Two patterns from it that might generalize:

**Shared data extraction**. Multiple phases needed the same data (SQLite user message, session context). We added a pre-extract phase that fetches once → immutable annotation container → all subsequent phases read-only. 5-second in-process TTL.

**State machine over sequential calls**. Instead of `phase1 → phase2 → crash_on_failure`, each phase declares `ok_state` / `err_state`. A failing phase routes to a fallback state rather than killing the pipeline.

## 6. Upstream suggestions

### Short term (docs)
- Promote the first-wins note in hooks.md from a passing sentence to a prominent warning box at the top of the `transform_llm_output` section
- Add an explicit counter-example for the "append" pattern: `return text` looks like a no-op but actually monopolizes the hook
- Safe pattern example: `return None` when no modification needed

### Medium term (diagnostics)
- Log a warning when a handler is skipped due to first-wins
- Startup check: multiple plugins on a first-wins hook → warn
- Add `priority` field for explicit ordering

### Long term (API)
- Split into `transform` (first-wins, for rewrites) and `annotate` (fire-all, for appends)
- Or add `mode` parameter: `mode="replace"` vs `mode="append"`

### Not recommended
- Changing first-wins to chain-all by default — breaks existing plugins

## References

- Hermes source: `plugins.py` (VALID_HOOKS), `turn_finalizer.py:342-357` (first-wins), `model_tools.py:1337`, `terminal_tool.py:2702` (two other first-wins hooks)
- Hermes docs: hooks.md (first-wins documentation)

---

*Environment: Hermes Agent 0.18.2 (pip), Linux. Privacy: specific plugin names and paths replaced with functional descriptions.*

---

# Hermes Agent Hook 体系研究：first-wins 踩坑记录、23 Hook 审计与绕过方案

> 一个插件部署了，从未生效。排查了很久。文档其实写了——我们没注意到。

---

## TL;DR

`transform_llm_output` 是 Hermes 三个 first-wins hook 之一（另两个：`transform_tool_result`、`transform_terminal_output`）。规则很简单：第一个返回非空字符串的插件胜出，后续插件被静默跳过。文档写了——但太容易被忽视，框架也没有任何诊断来提醒你。

我们在这个 hook 上注册了 7 个插件。6 个从未执行。本文记录排查过程、全部 23 hook 审计，以及我们怎么绕过去的。

- **上游 Issue**：[#64714](https://github.com/NousResearch/hermes-agent/issues/64714)
- **我们的方案**：output-orchestrator（52 测试，~17ms）

---

## 1. 发现过程

我们写了一个简单的输出守卫插件：扫描 AI 回复中是否出现 `max_token`、`truncat` 等关键词，有的话追加一条"上下文被截断"的警告。

部署。从未生效。

排查很久后，在 `turn_finalizer.py:342-357` 找到答案：

```python
# First hook to return a string wins; None/empty return leaves text unchanged.
for _hook_result in _transform_results:
    if isinstance(_hook_result, str) and _hook_result:
        final_response = _hook_result
        break  # ← 第一个非空 str → 停止迭代
```

另一个插件，在扫描顺序中排前面，在所有 code path 都返回 `response_text`——即使没有任何内容要追加。在 first-wins 下，`return text` 等同于"这个 hook 归我了"。

（后来发现 `hooks.md` 确实写了 first-wins。我们当时没注意到。这种模式——"文档技术上写了，但你不踩坑不会发现"——正是我们写这篇文章的原因。）

## 2. 影响范围

| 指标 | 数据 |
|------|:--:|
| 注册 `transform_llm_output` 的插件 | 7 |
| 实际执行的插件 | 1 |
| 被静默跳过的插件 | 6 |
| 受影响功能 | 关键词警告、上下文注入、锚点验证、媒体注入等 |

## 3. 根因：三种意图，一个 Hook

`transform_llm_output` 上的插件有三类使用意图：

| 意图 | 模式 | 举例 | 风险 |
|------|------|------|:--:|
| **观察**（不改内容） | `return None` | 安全标记扫描 | ✅ 安全 |
| **追加**（加内容） | `return text + suffix` | 关键词警告、上下文提醒 | 🔴 始终非空→独占 hook |
| **替换**（改写） | `return new_text` | 风格转换 | ⚠️ 互斥，设计合理 |

"追加"模式是陷阱。直觉告诉你"我没改内容，返回原文无害"。在 first-wins 下，这等同于"这个 hook 我独占"。

## 4. 全部 23 Hook 审计

修完 `transform_llm_output` 后，我们审计了全部 23 个 Plugin Hook。

### 4.1 按返回值语义分类

| 语义 | 数量 | 代表 Hook | 说明 |
|------|:--:|------|------|
| **first-wins** | 3 | `transform_llm_output`、`transform_tool_result`、`transform_terminal_output` | 第一个非空 str 胜出，`break` 跳过后续 |
| **fire-all** | 15 | `post_tool_call`、`on_session_*` 等 | 全部执行，返回值忽略 |
| **block** | 2 | `pre_tool_call`、`pre_gateway_dispatch` | `{"action":"block"}` 阻止执行 |
| **context 注入** | 1 | `pre_llm_call` | `{"context":"..."}` 注入文本 |
| **特殊** | 2 | `pre_verify`、`pre_api_request` | 各自独立行为 |

### 4.2 未经验证的观察

以下为读源码后的架构观察，未在生产中确认：

- **fire-all 类**：无错误回传机制，无执行顺序保障
- **block 类**：多个阻断器共存时无优先级
- **context 注入**：注入顺序影响最终上下文，无去重

## 5. 我们的方案：output-orchestrator

构建了唯一的 orchestrator 插件注册 `transform_llm_output`，内部用 State Machine 运行 9 个 Phase。只有一个插件，自然没有 first-wins 竞争。

```
RAW → p00_shared → RAW → p03_safety → SAFETY_CHECKED
     → p02_tier → TIERED → p01_keywords → KEYWORDS_OK
     → p04_reflection → KEYWORDS_OK
     → p06a_media → MEDIA_INJECTED → p05_context → MEDIA_INJECTED
     → p06b_reshoot → MEDIA_INJECTED → p07_anchor → ANCHORED
```

| 指标 | 值 |
|------|:--:|
| Phase 数量 | 9 |
| 测试 | 52/52 |
| 延迟 | ~17ms（无 API），最坏 3s（超时） |
| 旧插件退役 | 4 个 |

这是绕过方案，不是社区方案。两个可能泛化的模式：

**共享数据提取**。多个 Phase 需要相同数据（SQLite 读用户消息、会话上下文）。加了前置提取 Phase——一次拉取→不可变容器→后续 Phase 只读。5 秒进程内 TTL。

**状态机优于顺序调用**。不是 `phase1→phase2→崩溃`，而是每个 Phase 声明 `ok_state` / `err_state`。失败 Phase 回退到降级状态，不杀死整条管线。

## 6. 上游建议

### 短期（文档）
- 将 hooks.md 中 first-wins 的说明从一句话提升为醒目的警告框，放在 `transform_llm_output` 文档最前面
- 明确写出"追加"模式的反面示例：`return text` 看起来无害，实际会独占这个 hook
- 安全模式示例：无修改时 `return None`

### 中期（诊断）
- 因 first-wins 跳过 handler 时打印 warning
- 启动检查：多个插件注册同一个 first-wins hook → 告警
- 增加 `priority` 字段

### 长期（API）
- 拆分为 `transform`（first-wins，互斥改写）和 `annotate`（fire-all，追加标注）
- 或增加 `mode` 参数：`mode="replace"` vs `mode="append"`

### 不推荐
- 将 first-wins 默认改为链式 → 破坏现有插件

## 参考

- Hermes 源码：`plugins.py`（VALID_HOOKS）、`turn_finalizer.py:342-357`（first-wins 实现）、`model_tools.py:1337`、`terminal_tool.py:2702`（另两个 first-wins hook）
- Hermes 文档：hooks.md（first-wins 说明）

---

*环境：Hermes Agent 0.18.2 (pip)，Linux。隐私：插件名和路径已替换为功能描述。*
