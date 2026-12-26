# 理想知识库长什么样，以及我们改了什么（2026-12）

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
1. **内容日期**：chunks 加 `effective_date/effective_date_source` 并回填 184,529 行。分布：文件名 104,658、正文头 24,719、空 54,664、frontmatter 488。**空就空着，绝不回退 mtime**。
2. **池诊断**：搜索返回 `pool{... distinct_docs,max_same_doc,saturated}` + `rerank_skipped/rerank_failed`。实测一条查询 max_same_doc=14（top50 里同文档 14 段）。
3. **评测**：发现旧 80 题 eval 的 MRR=1.0 是假象（只看 top5 有没有结果、没有 gold）。新脚本按 gold source_file 判分，生产索引 473 题：R@1 .315 / R@5 .465 / MRR .372 / nDCG .396；分层 R@5 图文 .565 / 普通 .438 / 语音 .326。
4. **取代链最小版**：`supersedes:/valid_until:` frontmatter + `doc_supersession` 表 + `--as-of`；as-of 只看写入日期 ≤ 查询日的取代边（防泄漏）。5 条单测通过。现库无 frontmatter，对现有数据零影响。
5. **chunker 卫生**：`chunker_version`、`embedding_input_hash`；估算 token 软上限 6000（0.37% 超限）；最长 5 篇行级覆盖 100%。
6. **P2 未做**：多模态向量不做——pilot（200 图×21 查询）VL 直嵌 MRR@5 0.619 < OCR+BM25 0.857；外网 8B VL 向量也没有带来证据。

## 负结果（同样值钱）
- **内网 Qwen3-Embedding-8B（4096 维）比现用 1024 维 qwen3.7 差 −5.92pp R@5**（473 题）→ 免费 ≠ 更好。
- **「legacy 重嵌」被实测否决**：抽 100 篇 legacy-only 文档（1,649 chunks），cos(legacy, qwen3.7)=0.998（98.6%>0.999）；68 道 valid 题两边 R@5 完全一样（0.8824）。所以「58.4% 向量是旧模型」是**标签未回填**，不是两套空间 → 省下约 ¥22 全量重嵌。
- gbrain 复述：公开版 100k 只有 69.4%（原型 94.4%），100% 历史漏答在检索侧，`--until` 有取代边泄漏 → 排行榜数字不可直接当收益。
- 语义切分（Chroma 基准、arXiv 2410.13070）：固定 token 切分已够好，语义切分成本高收益有限。

## 成本
- 本轮升级：外网调用 < ¥0.01（473 题查询嵌入 13,217 tok）；其余内网免费。
- 若做（已否决）全量重嵌：~¥45。

## 局限
- 473 题是模型生成的单段事实题，缺时效/冲突/多跳；doc-level 指标；单次运行无置信区间。
- 无损重组只做行级抽查；token 上限只测量没强制切分。
- 池诊断只是可观测性，不改排序。
