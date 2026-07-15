# Hermes Agent Hook 体系研究：first-wins 的发现、分析与应对

> 一个输出守卫插件部署后从未生效——由此展开的对 Hermes Plugin Hook 体系的完整审计。

---

## TL;DR

Hermes 的 `transform_llm_output` hook 采用 **first-wins** 语义——第一个返回非空字符串的插件胜出，后续插件被静默跳过。此行为仅存在于代码注释中，文档未说明。我们的 7 个插件中 6 个因此从未执行。本文记录从发现到修复的完整过程，并审计了全部 23 个 Hook 的返回值语义。

- **上游 Issue**：[待提交](#上游issue)
- **我们的修复**：output-orchestrator 统一编排（52 测试，17ms）

---

## 1. 发现过程

我们有一个输出守卫插件，功能很简单——检测 AI 回复中是否出现 `max_token`、`truncat` 等关键词，如果出现就追加一条警告标签，提醒用户上下文被截断。

这个插件部署后，**从未生效**。

排查时发现：`config.yaml` 的 `plugins.enabled` 列表中，另一个插件排在它前面。这个插件在所有 code path 都返回 `response_text`——包括没有任何反面视角需要追加时。

为什么会因此导致后续插件失效？

答案在 `turn_finalizer.py:342-357`：

```python
# First hook to return a string wins; None/empty return leaves text unchanged.
for _hook_result in _transform_results:
    if isinstance(_hook_result, str) and _hook_result:
        final_response = _hook_result
        break  # ← 第一个非空 str → 停止迭代
```

`plugins.py` 按 `config.yaml` 中 `plugins.enabled` 列表顺序迭代。前面的插件始终返回非空字符串 → `break` → 后续所有插件的 handler 永远不会被调用。

## 2. 影响范围

| 指标 | 数据 |
|------|:--:|
| 注册 `transform_llm_output` 的插件 | 7 |
| 实际执行的插件 | 1 |
| 被静默跳过的插件 | 6 |
| 受影响功能 | 关键词警告、上下文注入、锚点验证、MEDIA 注入等 |

同一个 hook 上的 7 个插件各自承担不同职责——有的追加安全标记，有的检测截断，有的注入上下文提醒。first-wins 使它们变成了"只有一个能活"的竞争关系，而这个竞争是**隐性的**——没有日志、没有告警、没有指标。

## 3. 根因：三种意图，一个 Hook

`transform_llm_output` 上的插件实际上有三类使用意图：

| 意图 | 模式 | 举例 | 风险 |
|------|------|------|:--:|
| **观察**（不改内容） | `return None` | 安全标记扫描 | ✅ 安全 |
| **追加**（加前缀/后缀） | `return text + suffix` | 关键词警告、上下文提醒 | 🔴 始终非空→扼杀后续 |
| **替换**（改写内容） | `return new_text` | 风格转换、词汇替换 | ⚠️ 互斥，设计合理 |

**first-wins 对"替换"类插件是合理的**（两个风格转换不应该叠加），但对"追加"类是陷阱：开发者的直觉是"我没处理 = 返回原文 = 无害"。在 first-wins 下，`return text` 等同于"我独占了这个 hook"。

## 4. 全部 23 个 Hook 审计

排查完 `transform_llm_output` 后，我们审计了 Hermes 的全部 23 个 Plugin Hook。

### 4.1 按返回值语义分类

| 语义 | 数量 | 代表 Hook | 说明 |
|------|:--:|------|------|
| **first-wins** | 1 | `transform_llm_output` | 第一个非空 str 胜出，`break` 跳过后续 |
| **fire-all** | 15 | `post_tool_call`、`on_session_*` 等 | 全部执行，返回值忽略 |
| **可阻断** | 2 | `pre_tool_call`、`pre_gateway_dispatch` | `{"action":"block"}` 阻止后续执行 |
| **可注入** | 1 | `pre_llm_call` | `{"context":"..."}` 注入文本 |
| **可替换** | 2 | `transform_tool_result`、`transform_terminal_output` | 返回 str 替换原始输出 |
| **特殊** | 2 | `pre_verify`、`pre_api_request` | 各自独立行为 |

### 4.2 尚未验证的潜在问题

以下为读源码后的架构观察，**未在生产中触发**：

- **fire-all 类**（15 个）：无错误回传机制，无执行顺序保障
- **block 类**（2 个）：多个阻断器共存时无优先级
- **context 注入**（1 个）：多注入器顺序影响最终上下文，无去重
- **replace 类**（2 个）：是否也是 first-wins？仅注册了一个，无法验证

## 5. 我们的方案：output-orchestrator

修复方案：创建一个 **唯一的** orchestrator 插件注册 `transform_llm_output`，内部用 State Machine 运行 9 个 Phase：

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
| 延迟 | ~17ms（无 API），最坏 3s（反思超时） |
| 旧插件退役 | 4 个 |

**这不是社区方案**——它适合我们的场景，但本质是绕过 first-wins 的变通。真正的解决方案应该来自上游。

### 实施中的几个模式

**共享数据提取层**。多个 Phase 需要相同数据（SQLite 读用户消息、API 取会话上下文）→每个 Phase 各自拉取是重复 IO。我们加了一个前置 Phase，一次性提取→写入不可变容器→后续 Phase 只读。同 session 5 秒 TTL。适用于任何多阶段系统。

**状态机优于顺序调用**。不用固定顺序 `phase1→phase2→crash`，而是每个 Phase 声明 `ok_state` / `err_state`。失败的 Phase 回退到降级状态，不杀死整个管线。

**不可变数据容器**。`frozen dataclass` 作为 Phase 间传递的载体——原始文本永不被修改，只追加 annotation。

**pycache 是静默部署杀手**。修改 `.py` 后不生效只因 `.pyc` 缓存未清。持久进程 + 插件热更的经典陷阱。

**心跳哨兵 vs 重启风暴**。gateway 重启→cron 被 SIGTERM→状态残留 error→哨兵报告几十条"故障"。哨兵需要重启窗口宽限期。

**no_agent 脚本的零参数陷阱**。LLM 驱动的 cron 转 no_agent 模式→脚本从"有参数调用"变成"零参数调用"→崩溃。

## 6. 上游建议

### 短期（文档）
- 在插件开发指南中显式文档化 first-wins 语义
- 安全模式示例：无修改时 `return None`
- 警告：`return text`（无操作）也会扼杀后续插件

### 中期（诊断）
- 因 first-wins 跳过 handler 时打印 warning
- 启动检查：多插件注册 `transform_llm_output`→告警
- 增加 `priority` 字段

### 长期（API）
- 拆分为 `transform`（first-wins，互斥改写）和 `annotate`（fire-all，追加标注）
- 或增加 `mode` 参数

### 不推荐
- 将 first-wins 默认改为链式→破坏现有插件

## 上游 Issue

> ⚠️ 待提交。草案已就绪。

- 草案：[Upstream-Issue-Draft_transform_llm_output.md]()
- 提交后将在此处补充链接

## 关联

- **源码**：Hermes `plugins.py:135-175`（VALID_HOOKS）、`turn_finalizer.py:342-357`（first-wins 实现）
- **内部 ADR**：`ADR-0017-MADR.md`
- **Hook 研究报告**：`Hermes-Hook体系-研究报告.md`
- **CI 线索**：微软 ResearchStudio Guard 三档（#12）

---

*环境：Hermes Agent 0.18.2 (pip)，Linux，7 插件注册 transform_llm_output。隐私声明：本文已脱敏，具体插件名和路径已替换为功能描述。*
