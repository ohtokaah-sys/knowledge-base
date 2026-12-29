# 发布门禁的自证与假绿：一个可复跑的 shadow-only 内核契约

> 中文为规范源，英文版见 [release-gate-self-evidence-en.md](release-gate-self-evidence-en.md)。本文只陈述在公开仓库与 CI 回读中能复跑的事实；未把模型意见、未启用的强制门禁或未经测量的泛化写成结论。

## TL;DR

2026 年 12 月，我们把一个长寿命 agent 仓库的发布门禁重建为**一个内核、一层 profile、一组只读数据探针**，并以 **shadow-only** 方式上线：门禁真实执行、产出可审计 artifact，但**不是 required check、不阻断合并**。这次工作暴露的失败模式不是“模型不够聪明”，而是四类假绿：

1. **自证**：控制面从候选树读取自己的判据；候选可以改 policy、改 workflow、改 required contexts，然后批准自己。
2. **观测失真**：shadow 步骤 `exit 0` 掩盖了 gate 的 `rc=2`/崩溃；同名 required check 由候选推送伪造出 `success`。
3. **历史与隐私**：为“检测真实姓名”而把姓名/无盐摘要放进公开仓；修了 HEAD 却把旧值留在可达历史里。
4. **审计停不下来**：单会话一次“0 P0/P1”被多模型红队推翻；随后每轮又找出新的 P1（直到把“无法分界”一律按 P1 才算收敛）。

最终交付的边界是诚实的：**shadow-only 的代码/控制面 P0/P1 清零并全绿；enforce 未启用**，同名 required check 伪造、候选可改 required contexts、solo-owner 临时窗口等平台残余单列，不宣称门禁已强制。

## 1. 目标与硬边界

门禁要回答的问题只有一个：**这次提交相对一个不可被候选篡改的锚，是否满足已声明的契约？** 因此设计的第一原则不是“多查几条”，而是：

- 锚必须来自受保护 ref 的服务端事实：PR 用 `pull_request.base.sha`，push 用 `event.before`，release 用上一个稳定 tag；拒绝 `anchor == HEAD`，要求严格祖先。
- 控制面（policy/profile/runner/checks）只从锚处读取；候选 head 只作为**只读数据**：`--subject <readonly data dir>`，base 工具执行，subject 不进 `sys.path`，候选代码不执行。
- 唯一 verdict：`max_severity` / 退出码 `0/1/2/3`；缺输入、未知 key、空 scope、无 adapter 一律 fail-closed，不把“没查”当 PASS。
- 契约声明化：`gate-manifest`（31 项）+ 自动 registry/lock；CI 矩阵、profile checks、外部证据和 advisory 分开；**required.checks 才阻断**，advisory 不冒充阻断。
- 豁免（waiver）只能由 base 的 `GATE_ANCHOR_SHA` 或 `--local-dev + HEAD~1` 读取；owner 必须在 `governance.owners`；缺 base、旧祖先、自签、无关 target 全部拒绝。
- 影子不是第二套门禁：`shadow-only` 是同一个内核的 `--shadow` 开关；不是 required、不阻断；enforce 需单独平台决策。

## 2. 哪些假绿被真实抓到

| 失效模式 | 现象 | 处置 |
|---|---|---|
| 候选自证 | 同 PR 改 policy / workflow 会弱化自己的判据 | 控制面/锚读 base；候选只读数据 |
| 新增文件逃逸 | 只存在于候选 head 的文件绕过 judge 视图 | `_prune_to_tracked` 用候选 head 的 tracked 列表；`materialize(head_sha)` |
| 空 result 仍绿 | `set +e ... exit 0` 下 python 崩溃/空 artifact 也是 success | 校验 `/tmp/gate_result.json` 非空、可解析、`rc∈{0,1,2}` 且与进程 rc 一致；缺失/损坏 exit 1；artifact `if-no-files-found: error` |
| 探针扫错树 | name-hygiene probe 用 control 的 `ROOT` 扫 base，候选 head 未检查 | probe 显式传 judge root；base 代码、候选数据 |
| required 缺关键 job | 名称卫生只在 full/evidence，但 required 只列 portable/secrets | 保护集合扩为 6 个 required contexts：portable 3.10/3.11/3.12、secrets、full、evidence（仍不是 gate 的 enforce） |
| 密钥过宽 | CI secret 放 workflow/job 顶层，第三方 action 也可读 | 仅 `make ci` / `make evidence` 两个 step 注入；shadow 仅 gate.yml 自身需要时白名单该 key |
| 公开仓真名 | 别名表/部署字面量以明文进 profile，旧历史已公开 | 明文别名与旧示例移除；仅 hash/HMAC 别名；**旧历史归档为 private archive，新仓重建干净历史** |
| 无盐摘要 | `sha256(name)` 对 2 字姓名可暴力还原 | 改为 keyed `hmac-sha256:<len>:<hex>`；key 只在 CI secret/本地 env；加 **canary**，无 key/错 key/轮换 key 都 rc=2，不静默 0 命中 |
| 文档反向 | 文档仍写“码点/旧历史例外/无需 key” | 文档随实现改；残余死引用/P2 列表留档，不冒充已清 |

平台层仍有两类**不能靠代码修**的问题：同名 required check 可由候选推送伪造（F01）；required contexts 来自候选可改的 `ci.yml`（F04）；solo-owner 在没有第二 reviewer 的情况下需要临时保护窗口（F06）。因此本仓的答案是：**不启用 enforce**，把影子产物和证据交出来，等平台机制决定。

## 3. 可复跑的契约与证据

- **37 个门禁自测模块**（`tools/gate/*_selftest.py`）在最终树上全绿；每个关键修复都先落阳性/阴性/变异夹具，再改代码。
- **GateManifest** 31 项，`manifest --check` rc0；声明集合 = 实际执行集合 = CI 集合；`lock` 与 `HEAD` 一致（曾在中间提交因只改 battery 未重生成 lock 而 HEAD 自身 `manifest --check` rc1，被审计抓到后修复）。
- **CI**：`portable` 3.10/3.11/3.12 + `secrets` + `full` + `evidence` 六个 required contexts 全绿；`gate-shadow` 成功执行，artifact 非空（最终验证为 1963B），其中 `data_subject` 7 个探针全部 pass。
- **质量**：`quality_checks.py` 185 个文件、DEBT now=0、grandfathered=0、hard_fail=0；没有通过改阈值/加 `noqa` 凑绿。
- **基线**：`docs/TEST_BASELINE.md` 由 `gen_baseline.py` 生成，本机 HOME 与空白 HOME 两行逐列一致（legacy 9/0/0，契约 9/0/9，冒烟 96/0/9，用例 31/0/3/34，RC=0）；`--check` rc0。
- **名称卫生**：tracked 479、scanned 479、aliases 10、hits 0；alias 是 HMAC 条目 + canary；错误 key/无 key 都是 rc2。
- **影子产物**：`gate_result.json` 含 mode/head/anchor/counts/items；`rc=2` 的 UNVERIFIED 项（外部 CI contexts、控制面变更）如实保留，不折成 PASS；shadow 工作流成功不等于 gate PASS，两者在文档和报告中分开写。

复跑（有 `GATE_NAME_ALIAS_KEY` 时；没有 key 的名称检查会 fail-closed rc2）：

```bash
git clone https://github.com/ohtokaah-sys/qing-plugins.git
cd qing-plugins
export GATE_NAME_ALIAS_KEY=...   # 仅本地/CI secret，不写入仓库
python3 -m tools.gate.manifest --check
python3 tools/check_name_hygiene.py
python3 tools/quality_checks.py --root . --baseline tools/quality_baseline.json \
  --thresholds tools/quality_thresholds.json --assert-debt
python3 tools/gen_baseline.py --check
python3 tests/generalization/attack_battery.py --tree . --gate
```

## 4. 审计方法本身也需要契约

我们不再接受“一次单会话审完，0 P0/P1，所以发布”。最终采用：

- 多个独立会话并发，每个会话绑定**一个**模型；内网模型可看本地只读审计，外网模型只收脱敏包（`sanitize_accept.sh --strict` RC0；无密钥/内网地址/未脱敏原文）。
- 模型失败、超时、content 为空如实记为“无模型意见”，**不算通过**；模型意见只是参考，由本地证据复核。
- 收敛判据：**P0/P1 清零；P1/P2 无法分界一律算 P1；多数有效模型认为只剩 P2 才继续**。每轮发现先转成变异用例，再修；修完重跑并复查。
- 审计 clone 必须是**干净 clone**；旧 clone 的 dangling 对象/旧 refs 不能当 public 历史（这次真的因此一度误报旧 blob，后来用干净 clone 纠正）。
- 隐私按“最干净”处理：修 HEAD 不够；公开历史里的旧摘要/旧提示/merge 作者同样处理。旧仓改名 private archive 保留审计轨迹，新仓用单提交干净历史重建。

这不是“审计到没有发现问题”，而是：**在明确范围（shadow-only）内，已知 P0/P1 清零、每条发现都有证据与夹具、剩余 P2 与平台残余有账，才允许停。**

## 5. 限制与未证明的事

- **enforce 未启用**；F01 同名 required check 伪造、F04 候选可改 required contexts、F06 solo-owner 窗口、F10 首次 push 平台行为仍是残余；“shadow 绿”不等于“合并被门禁阻断”。
- 未证明“任意仓库/任意语言”：Python + 最小 shell adapter 之外的 JS/Go 等无 adapter 会返回 `UNVERIFIED(no-adapter-for:)`；portability 矩阵只把实测过的格子记为 tested。
- 名称卫生的 key 在 CI secret/本地 env；公开 fork PR 没有 secret 时该检查 fail-closed（UNVERIFIED），不能把这种 UNVERIFIED 当成 PASS。
- shadow 工作流与 CI 并发启动时，外部 contexts 可能因竞态为 UNVERIFIED；这是影子观测的已知语义，不把它折成通过。
- 模型审计不是数学证明；多数意见也会错，最终仍需本地可复跑证据与人工判断。文中所有数字都以最终仓库的命令回显为准；未复跑的数字不写成已验证。

## 参考

- 仓库：<https://github.com/ohtokaah-sys/qing-plugins>
- 旧历史私有归档仅用于审计追溯，不提供公开访问；公开仓只保留干净历史。
- 相关上游条目 PR（Hermes 插件目录，公开）：<https://github.com/NousResearch/hermes-agent/pull/173487>
