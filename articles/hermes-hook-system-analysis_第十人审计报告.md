# 第十人审计报告：hermes-hook-system-analysis.md

> 审计对象：`/home/ohtok/knowledge-base/articles/hermes-hook-system-analysis.md`
> 审计日期：2026-07-15
> 审计方法：逐节点挑战 + 上游源码对照验证 + 隐私扫描

---

## 一、三处已知事实错误——对照检查

上游 Issue 审计已发现三个事实错误。本文是否也存在？

### ❌ F1：「唯一 first-wins hook」— 文章同样错

**文章原文（§4.1 表格）：**
> | first-wins | 1 | `transform_llm_output` | 第一个非空 str 胜出，`break` 跳过后续 |

**文章原文（§4.2）：**
> | replace 类（2 个）：是否也是 first-wins？仅注册了一个，无法验证

**事实：** 三个 transform hook **全部**是 first-wins，不是只有 `transform_llm_output`：

| Hook | 证据文件 | 证据 |
|------|---------|------|
| `transform_llm_output` | `turn_finalizer.py:357` | `break  # First non-empty string wins` |
| `transform_terminal_output` | `terminal_tool.py:2688` | `"first valid string return wins"` |
| `transform_tool_result` | `test_transform_tool_result_hook.py:80` | `test_first_valid_string_return_replaces_result` |

此外 `pre_tool_call` 和 `pre_gateway_dispatch` 也使用 first-wins 变体（"first valid block wins" / "first recognized action dict wins"）。

**结论：** 文章说「仅注册了一个，无法验证」——但实际上上游源码和测试已经明确证实这三个 hook 都使用 first-wins。不需要「验证」，只需要**读源码**。§4.1 的分类表把"first-wins"和"可替换"分成两类是**分类错误**——它们就是同一件事。

---

### ❌ F2：「未文档化」— 文章同样错

**文章原文（TL;DR 第 9 行）：**
> 此行为仅存在于代码注释中，文档未说明。

**事实：** 官方文档 `hooks.md` L1263 明确记载：

> **First non-empty string wins** when multiple plugins register — mirroring `transform_tool_result`.

该文档是在上游 Issue 审计中定位到的。文章声称 first-wins「未文档化」是完全错误的。

**准确的说法应该是：** 文档确实记录了 first-wins 语义，但不**醒目**——它埋在 `transform_llm_output` 章节的返回值说明中，普通开发者可能扫一眼就跳过。真正缺失的是「`return text`（看似无害的返回原文）也会扼杀后续插件」这个陷阱的明确警告。

---

### ❌ F3：「plugins.enabled 顺序」— 文章同样错

**文章原文（§1 第 36 行）：**
> `plugins.py` 按 `config.yaml` 中 `plugins.enabled` 列表顺序迭代。

**事实：** `_get_enabled_plugins()` 返回 `set(enabled)`——Python `set` 是无序的。config.yaml 中 `plugins.enabled` 列表的顺序在转为 set 后**丢失**。实际执行顺序由：
1. manifest 扫描顺序
2. winners dict 插入顺序
3. 插件加载顺序（bundled → user → project → entrypoint）

共同决定，与 config.yaml 中 `plugins.enabled` 列表顺序**无关**。

**注意：** 上游 Issue Draft（`Upstream-Issue-Draft_bilingual.md:25`）也有同样错误——说明这个错误从研究阶段就存在，一直传递到了最终文章。

---

## 二、逐节点断言挑战

### §1 发现过程

| 断言 | 评估 | 说明 |
|------|:--:|------|
| "另一个插件排在它前面" | 🟡 部分正确 | 顺序确实影响执行，但「排在前面」的原因不是 config.yaml 列表顺序，而是 manifest 扫描顺序 |
| `turn_finalizer.py:342-357` 行号引用 | 🟢 正确 | 源码确认为 L339-357（行号有微小偏移，但引用准确） |
| "`plugins.py` 按 config.yaml 列表顺序" | 🔴 错误 | 见 F3 |

### §2 影响范围

| 断言 | 评估 | 说明 |
|------|:--:|------|
| "注册 `transform_llm_output` 的插件 7 个" | ⚪ 无法验证 | 属于本地环境数据，上游无法验证。但在文章语境中可信 |
| "实际执行的插件 1 个，被跳过的 6 个" | ⚪ 无法验证 | 同上 |
| "没有日志、没有告警、没有指标" | 🟡 需细化 | 严格说，`invoke_hook` 层不知道 consumer 端的 break 逻辑——所以确实没有跳过告警。但钩子异常会被 `try/except` 捕获并打 warning |

### §3 根因分析

| 断言 | 评估 | 说明 |
|------|:--:|------|
| 三种意图分类（观察/追加/替换） | 🟢 正确 | 分析框架合理，核心陷阱（`return text` = 独占 hook）识别准确 |
| "first-wins 对替换类合理" | 🟢 正确 | 两个互相排斥的风格转换不应叠加——这确实是合理设计 |
| "`return text` 等同于我独占了这个 hook" | 🟢 正确 | 这是文章的核心洞察，表述准确 |

### §4 全部 23 个 Hook 审计

| 断言 | 评估 | 说明 |
|------|:--:|------|
| "23 个 Hook" | 🟢 正确 | 逐个数 VALID_HOOKS 确认为 23 |
| 六类分类（first-wins/fire-all/可阻断/可注入/可替换/特殊） | 🔴 分类错误 | "first-wins"和"可替换"是同一类——3 个 transform hook 都是 first-wins。`pre_tool_call` / `pre_gateway_dispatch` 的 block 变体也是 first-wins |
| "first-wins 数量 = 1" | 🔴 错误 | 至少 3 个（transform_llm_output + transform_tool_result + transform_terminal_output），加上 block 变体共 5 个 |
| "replace 类：是否也是 first-wins？仅注册了一个，无法验证" | 🔴 错误 | 不需要「验证」——读源码即可确认。且说「仅注册了一个」是本地经验，不能推广为上游事实 |
| "fire-all 类 15 个：无错误回传机制，无执行顺序保障" | 🟡 夸大 | `post_tool_call`、`on_session_*` 等是 fire-all 观察者，但错误回传并非设计目标——这些 hooks 的契约就是只观察不干预。说「无执行顺序保障」是对的，但把设计选择当缺陷描述不够准确 |
| "block 类 2 个：多个阻断器共存时无优先级" | 🟡 不准确 | `pre_tool_call` 实际是 first-wins：第一个触发 block 的插件胜出，后续被跳过。这本身就是一种优先级机制 |

### §5 output-orchestrator 方案

| 断言 | 评估 | 说明 |
|------|:--:|------|
| "9 个 Phase" | ⚪ 无法验证 | 内部实现细节 |
| "52/52 测试" | ⚪ 无法验证 | 同上 |
| "~17ms，最坏 3s" | ⚪ 无法验证 | 性能指标，无法独立复现 |
| "旧插件退役 4 个" | ⚪ 无法验证 | 同上 |
| "这不是社区方案" | 🟢 正确 | 承认了方案的局限性 |
| **pycache 陷阱** | 🟡 过度披露 | 与文章主题（hook first-wins）关联弱，属于通用 Python 知识 |
| **心跳哨兵 vs 重启风暴** | 🟡 过度披露 | 同上，且透露了内部监控基础设施 |
| **no_agent 零参数陷阱** | 🟡 过度披露 | 同上，属于 Hermes cron 特定知识而非 hook 体系 |

### §6 上游建议

| 建议 | 评估 | 说明 |
|------|:--:|------|
| "在插件开发指南中显式文档化 first-wins 语义" | 🔴 建议已过时 | hooks.md L1263 已文档化。应改为「更醒目地标注陷阱：`return text` 会扼杀后续插件」 |
| "安全模式示例：无修改时 `return None`" | 🟢 已有 | hooks.md 示例代码已包含 `return None  # pass through unchanged` |
| "因 first-wins 跳过 handler 时打印 warning" | 🟡 可行但受限 | consumer 层（turn_finalizer.py）的 break 不可被 invoke_hook 层感知——需要架构调整 |
| "启动检查：多插件注册同一 hook → 告警" | 🟢 可行 | 低侵入，在注册时即可检测 |
| "增加 `priority` 字段" | 🟡 可能被拒 | 上游 AGENTS.md 明确说"Speculative infrastructure"——无 concrete consumer 的扩展点不被接受 |
| "拆分为 `transform` + `annotate`" | 🟡 合理但侵入性高 | 新增 hook = 永久承诺。与上游 AGENTS.md 的"Adding a hook is easy; removing one after plugins depend on it is hard"直接冲突 |
| "不推荐将 first-wins 默认改为链式" | 🟢 正确 | 会破坏现有插件 |

---

## 三、隐私审计

### 通过项 ✅

- ✅ 无真实姓名（"杨旸"/"保和"等未出现）
- ✅ 无邮箱地址
- ✅ 无 GitHub 用户名（ohtokaah-sys 未出现）
- ✅ 无 IP 地址
- ✅ 无实际文件路径（仅"plugins.py"、"turn_finalizer.py"两个核心源码文件引用）
- ✅ 无 API key / token
- ✅ 插件名已脱敏（"output guard that appends keyword warnings"、"output-orchestrator" 均为通用描述）
- ✅ 结尾有隐私声明

### 需处理项 ⚠️

| 位置 | 问题 | 建议 |
|------|------|------|
| §5 "pycache 是静默部署杀手" | 透露内部 Python 部署模式 | 删除或缩短为一句通用提醒 |
| §5 "心跳哨兵 vs 重启风暴" | 透露内部监控基础设施（no_agent cron、心跳哨兵） | 删除——与 hook 主题无关 |
| §5 "no_agent 脚本的零参数陷阱" | 透露 Hermes cron 特定知识 | 删除——属于 Hermes 运维知识，非 hook 体系 |
| "关联" §：`ADR-0017-MADR.md` | 内部 ADR 引用 | 删除——公开读者无法访问 |
| "关联" §：`Hermes-Hook体系-研究报告.md` | 内部文件名引用 | 删除或替换为通用描述 |
| "关联" §：`微软 ResearchStudio Guard 三档（#12）` | 可能包含内部 issue 编号 | 删除或脱敏 |

---

## 四、文章结构与可读性评估

### 优点 ✅

- TL;DR 格式清晰，读者可以快速判断是否继续阅读
- 三意图分类（观察/追加/替换）作为分析框架，直观有效
- 表格化对比（影响范围、Hook 分类、建议层级）结构清晰
- 从发现→影响→根因→全量审计→方案→建议的叙事逻辑流畅
- "上游 Issue" 占位符明确标注"待提交"，诚实

### 问题 ⚠️

| 问题 | 建议 |
|------|------|
| 上游 Issue 仍为"待提交"状态 | 公开发布前完成提交（或注明"已知晓上游 Issue 审计反馈，本文已据此修正"） |
| "关联"部分的内部引用无法被公开读者访问 | 删除或改为通用引用 |
| §5 实施细节过于冗长（~30 行、6 个模式），偏离 hook 体系主题 | 缩减为核心 2-3 句概括，删除 pycache/心跳/no_agent 等与主题无关的旁支 |
| 从"发现一个 bug"到"审计 23 个 hook"到"output-orchestrator 方案"的跳跃在叙事上有点突兀 | 考虑在 §1 末尾加一句过渡："发现一个 hook 的问题后，我们决定审计全部 23 个 hook 的返回值语义——结果发现 first-wins 并非孤例" |
| §4.2 "尚未验证的潜在问题" 标记为"未在生产中触发"但很多条目实际已可验证 | 改为"读源码确认"而非"未验证" |

---

## 五、修正建议汇总

### 🔴 必须修正（事实错误）

1. **§4.1 分类表**：将"first-wins: 1"改为"first-wins: 3（transform_llm_output、transform_tool_result、transform_terminal_output）"，且 "可替换" 类应与 first-wins 合并
2. **§4.2**：删除"是否也是 first-wins？仅注册了一个，无法验证"——改为"读源码和测试可确认：全部三个 transform hook 都使用 first-wins"
3. **TL;DR + §1**：将"文档未说明"改为"官方文档 hooks.md L1263 已记录 first-wins 语义，但不够醒目——真正缺失的是「追加模式会扼杀后续插件」这个陷阱警告"
4. **§1 第 36 行**：删除"`plugins.py` 按 `config.yaml` 中 `plugins.enabled` 列表顺序迭代"——改为"hook 执行顺序由 manifest 扫描顺序决定（config.yaml 中 `plugins.enabled` 作为 set 处理，列表顺序不保留）"

### 🟡 建议修正（准确性提升）

5. **§4.2 fire-all 类描述**：从"无错误回传机制，无执行顺序保障"改为"设计为观察者模式——返回值被忽略是设计意图，非缺陷"
6. **§4.2 block 类描述**：补充说明 `pre_tool_call` 实际也是 first-wins（"first matching block directive wins"）
7. **§6 建议#1**：从"文档化 first-wins 语义"改为"在文档中更醒目地标注'追加陷阱'——开发者的直觉 `return text`（不修改就返回原文）会无意中扼杀后续所有插件"
8. **§6 建议#3**：补充说明实现可行性限制——consumer 端 break 不可被 invoke_hook 层感知

### 🟢 建议修正（可读性/隐私）

9. **§5 实施模式**：删除 pycache、心跳哨兵、no_agent 三个与 hook 体系无关的旁支
10. **§5 Phase 数量**：从"9 个 Phase"改为"多个 Phase"（减少内部架构暴露）
11. **"关联" §**：删除三个内部引用，或替换为通用描述
12. **上游 Issue 章节**：在公开发布前完成提交并更新链接

---

## 六、总体评价

| 维度 | 评级 | 说明 |
|------|:--:|------|
| 核心发现价值 | 🟢 高 | first-wins 导致追加类插件被静默跳过的陷阱是真实的、有价值的发现 |
| 分析方法 | 🟢 好 | 三意图分类 + 23 hook 全部审计的方法论扎实 |
| 事实准确性 | 🔴 需修正 | 三处关键事实错误（"唯一"、"未文档化"、"plugins.enabled 顺序"）必须修正后才能发布 |
| 建议可行性 | 🟡 部分问题 | 建议#1 已过时（文档已有），建议#2 需架构调整才能实现 |
| 隐私安全 | 🟢 基本安全 | 核心隐私已脱敏，但 §5 旁支和 "关联" § 需清理 |
| 可读性 | 🟢 好 | 结构清晰，叙事流畅，表格化对比有效 |

---

**关键发现：** 文章的核心价值（发现 first-wins 导致追加插件被静默跳过的陷阱）是真实的、有价值的。问题在于三个事实错误（全部继承自上游 Issue Draft 的原始错误）必须在公开发布前修正。修正后，这是一篇优秀的技术审计文章。

**一句话直觉：** 文章说的是真事，但三个关键事实说错了——修完就能发。
