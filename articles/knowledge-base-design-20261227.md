# 理想知识库长什么样，以及我们改了什么（2026-12-27 · 更新版）

## 一句话
知识库的准确性 ≈ 检索召回 × 时效口径 × 切分粒度；缺一个，模型再强也救不回来。

## 理想：七层 + 可检查判据
- L0 采集：每条有来源、入库时间、**内容日期（缺失就空着，别用 mtime 冒充）**、内容哈希
- L1 解析：图文→OCR+描述文本；录音→带时间戳转写；表格保留结构
- L2 切分：结构边界 + token 预算；chunk 带版本号与输入哈希；无损重组可验证
- L3 索引：BM25 + dense 双路；一个索引一个嵌入模型；VL 向量只做第二路辅助
- L4 检索：混合召回 → 按文档配额 → rerank → 预算；输出 `pool_saturated`；rerank 失败打戳
- L5 记忆与时效：effective_date+source；supersedes/valid_until；as-of 查询；相对时间锚定
- L6 评测：预注册 + 留出 + 确定性判分 + 负结果台账；Recall@5、nDCG@5、每正确解答成本

## 我们改了什么（加法，没动向量）
1. **内容日期**：chunks 加 `effective_date/effective_date_source` 并回填 184,529 行。分布：文件名 104,658、正文头 24,719、空 54,664、frontmatter 488。**空就空着，绝不回退 mtime**。默认接入过滤：`date_mode=filter`（丢弃 effective_date 晚于 as_of/今天的条目；空日期保留）；473 题上 off 与 filter 等价（R@5 .4651）。
2. **池诊断**：搜索返回 `pool{... distinct_docs,max_same_doc,saturated}` + `rerank_skipped/rerank_failed`。实测一条查询 max_same_doc=14（top50 里同文档 14 段）。
3. **评测**：发现旧 80 题 eval 的 MRR=1.0 是假象（只看 top5 有没有结果、没有 gold）。新脚本按 gold source_file 判分，生产索引 473 题：R@1 .315 / R@5 .465 / MRR .372 / nDCG .396；分层 R@5 图文 .565 / 普通 .438 / 语音 .326。
4. **取代链最小版**：`supersedes:/valid_until:` frontmatter + `doc_supersession` 表 + `--as-of`；as-of 只看写入日期 ≤ 查询日的取代边（防泄漏）。5 条单测通过。现库无 frontmatter，对现有数据零影响。
5. **chunker 卫生**：`chunker_version`、`embedding_input_hash`；估算 token 软上限 6000（0.37% 超限）；新文档在 embed 前按 6000 估算 token 再切（split_oversize，单测 PASS），历史只标记不动；最长 5 篇行级覆盖 100%。
6. **P2 未做**：多模态向量不做——pilot（200 图×21 查询）VL 直嵌 MRR@5 0.619 < OCR+BM25 0.857。

## 落地后的三轮跟进实验（同 473 题 sandbox）
- **改前=改后**：旧版/新版 search 各跑 3 题，返回的 `faiss_index` 列表 3/3 相同 → P0/P1 不改排序，0 提分是结构性的。
- **per-doc 配额前置**（无 rerank 的离线模拟）：不限 R@5 .7442 → cap 3 .7484 → **cap 2 .7526（+0.84pp）**，R@10 +1.27pp。**但带 rerank 后不成立，见下 A2。**
- **时效题（79 题，题面带年月）**：hybrid R@5 .7089 → 加 `effective_date` 年月过滤 **.7595（+5.06pp）**，R@1 .5823→.6456。**注意局限**：题面给了年月、只 80 篇/826 chunk、日期取自文件名、无判官复核——不能当生产预期。
- **对话整段返回（观察）**：语音类 hybrid R@1 .3605 vs R@5 .6395（n=86）→ 只回 top-1 整篇命中 .36，低于给 5 段 .64；整段返回要配合更多召回窗口。

## A1/A2 门禁实验（2026-12-27 补；内网出题，embedder 同生产）
- **A1 严格时效**（30 个同族文档「截至 D 日」题；题面只给 cutoff、不给答案日期）：baseline R@5 .8667 / R@1 .7667，**30.0% 的查询 top5 里出现 D 之后的文档**；加 `effective_date <= D` 的 as-of 过滤后 **R@5 .9333 / R@1 .8000，泄漏 0%**。样本小（30 题），仅方向性。
- **A2 带 rerank 的 per-doc cap**（473 valid，471 成功，qwen3-rerank top50）：base R@5 .8365 / MRR .7466；前置 cap2 .8365 / .7465；cap3 .8365 / .7475 → **无 rerank 时模拟的 +0.84pp 在 rerank 后消失** → 不做前置 cap，保留后置 per_doc_max=2。
- 代价：A2 两次 rerank 运行共约 17.6M token ≈ ¥8.8（估算；含一次因脚本 bug 的重跑）。

## 负结果（同样值钱）
- **内网 Qwen3-Embedding-8B（4096 维）比现用 1024 维 qwen3.7 差 −5.92pp R@5**（473 题）→ 免费 ≠ 更好。
- **「legacy 重嵌」被实测否决**：抽 100 篇 legacy-only 文档（1,649 chunks），cos(legacy, qwen3.7)=0.998（98.6%>0.999）；68 道 valid 题两边 R@5 完全一样（0.8824）。所以「58.4% 向量是旧模型」是**标签未回填**，不是两套空间 → 省下约 ¥22 全量重嵌。
- gbrain 复述：公开版 100k 只有 69.4%（原型 94.4%），100% 历史漏答在检索侧，`--until` 有取代边泄漏 → 排行榜数字不可直接当收益。
- 语义切分（Chroma 基准、arXiv 2410.13070）：固定 token 切分已够好，语义切分成本高收益有限。

## 成本
- 第一轮升级：外网调用 < ¥0.01（473 题查询嵌入 13,217 tok）；其余内网免费。
- 跟进实验：查询嵌入约 15k tok ≈ ¥0.008；出题用内网模型。
- 若做（已否决）全量重嵌：~¥45。

## 下一步/待验证
- 严格时效（A1，30 题）与 rerank-cap（A2，471 题）已跑，见上；A1 样本仍小（30 题）、无判官复核。
- 周跑：`kb_weekly_report.py` 与 `kb_supersession_sync.py` 每周一 09:00（cron，no-agent，local）
- 473 题是模型生成的单段事实题，缺时效/冲突/多跳；doc-level 指标；单次运行无置信区间。
- 无损重组只做行级抽查；token 上限已对新文档强制（split_oversize），历史不动。
- 池诊断只是可观测性，不改排序。
