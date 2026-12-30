# 个人知识库

## 目录

### 隐私审计

- [Open-Source Release Privacy Audit：开源发布隐私审计方法论](articles/open-source-privacy-audit-methodology.md)——机械正则 + LLM 语义双轨审计、git 历史盲区与孤儿分支重建、案例全杀原则（2026-08-06 双仓库实战沉淀）

### 发布门禁 & 证据

- [发布门禁的自证与假绿：一个可复跑的 shadow-only 内核契约](articles/release-gate-self-evidence-zh.md)——中文规范源；锚定控制面、只读数据探针、GateManifest、假绿失效模式、隐私清理与多模型审计判据（[English](articles/release-gate-self-evidence-en.md)）

### 检索 & 语义分块

- [Semantic Chunking：标题硬切 → 语义合并 → 标题链前缀](articles/semantic-chunking-methodology.md)——1600 查询评测 MRR@5 0.374→0.463（+23.8%），诚实的失败地图（2 条实测 + 3 条设计死路）

### 知识库设计

- [从测量到改造：个人知识库升级的完整方法论（2026-12）](articles/knowledge-base-design-20261227.md)——六步闭环 + 9 个实验（含负结果）+ 工程实现 + 成本-收益决策（为什么没做图片描述）（[English](articles/knowledge-base-design-20261227.en.md)）

### 系统提示工程

- [Progressive Disclosure：系统提示从 239KB 压缩到 34KB](articles/progressive-disclosure.md)——三层渐进式披露 + Governance Decay Guard，97.5% 缓存命中，零约束丢失

### 插件架构 & Hook 系统

- [Hermes Agent Hook 体系研究：first-wins 的发现、分析与应对](articles/hermes-hook-system-analysis.md)——23 种 hook 完整审计、first-wins 语义缺陷、orchestrator 架构方案

### 审查方法论

- [方案设计与代码审查能力构建手册](review-playbook/README.md)——三条公理（执法外移／证据优先／收敛有判据）+ 16 项能力判据 + 14 章方法与 6 个模板；包内自带自检器，`python3 tools/doc_consistency_check.py .` 应为 FAIL=0

### LLM 评测方法

- [技能库的意图路由：一次负结果与可复跑的评测方法](articles/intent-routing-negative-result-zh.md)——294 个 skill 全量注入 14,735 字符（≈3.7–5.3k tokens）；预筛 recall@1 3.3%/15.4%/21.1%；历史加载标签与独立判据一致率 50%，双人复核一致率 66.7% → 结论：不做路由，重启条件是双人一致率 ≥85% 的考题集（[English](articles/intent-routing-negative-result-en.md)）
- [人格模拟器三期预登记评测：结论是不能替本人做判断](articles/persona-simulation-eval.md)——七阶段预登记评测、三判者双序与两次重复；负结果不翻案、一项未复现并列，附 2 张图与脱敏聚合复核包（`repro/persona-simulation-eval/`，只含 Phase 4 聚合数字，不含 Phase 1 原始明细）

## 关于

本仓库记录工程实践中的技术决策、架构分析和教训。每篇文章都是独立的研究笔记，可被引用和复用。

提交历史与隐私披露：当前及后续提交使用 GitHub noreply 邮箱；2026-11-28 的 3 条历史提交的提交者邮箱为个人邮箱（此处不列具体地址），历史未重写（改写会变更提交哈希）。
