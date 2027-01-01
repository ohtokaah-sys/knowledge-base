# 发布门禁的自证与假绿：一个可复跑的 shadow-only 内核契约

> 中文为规范源，英文版见 [release-gate-self-evidence-en.md](release-gate-self-evidence-en.md)。本文只陈述在公开仓库与 CI 回读中能复跑的事实；未把模型意见、未启用的强制门禁或未经测量的泛化写成结论。
>
> **本文对应 qing-plugins 代码基线 `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`**（短 `87ee246`，A9；相对 `6774267` 共 322 个提交，`git rev-list --count A9` = 329 提交；tracked 516）。最终 main 以 `git ls-remote` 现读为准：2027-01-02 回读 `HEAD` = `refs/heads/main` = `87ee246`（329 提交；若其后基于 A9 的 docs-only D3 落地，HEAD 含 docs-only = 330 提交 / 323 over `6774267`，属正常 double-anchor——数字与 CI 锚在代码基线 A9，文档 HEAD 另记）。提交身份口径不再称「全部 noreply」：329 提交 = 244 条 `ohtokaah-sys` + 83 条 `ohtok`（两类提交邮箱均为 GitHub noreply）+ 2 条 `qing@local`（本地证据身份，policy `allowed_emails` 已声明）。迭代18（清残）：① `.gitleaks.toml` allowlist 由整文件路径豁免改为两条精确 regex（`t12-5-synthetic-fixture-key`、`NEVER_PRESENT_ALIAS_16S3`），gitleaks 全历史扫描 no leaks；② `docs/TEST_BASELINE.md` 在 A9 复跑刷新（`gen_baseline.py --check` RC0）；③ CI artifact 字节回读（仅 gitleaks SARIF，无其它 gate artifact）；④ 单一机读 `tools/release_facts.py` + `release-facts.json` + `make release-facts-check` 引入（R18-B）；⑤ `.gitleaks.toml` 与 `release-facts.json` 入 `CONTROL_EXTRA`（R18-C1；A8 `fb1fe5f` CI full 因 release-facts 根文件 mixed 失败 → 修正后锚 A9 全绿）；快照摘要 `1e1fef01…`。历史（迭代13–17）见 §4.1–§4.5。
>
> 复跑时先 checkout 该提交（本地 clone 示例；已 push 后也可 `git fetch origin <sha>`）：
>
> ```bash
> git clone https://github.com/ohtokaah-sys/qing-plugins.git
> cd qing-plugins
> git checkout 87ee246e3831b3e7a6f5afbd0340e71dbd5acea5  # 代码基线 A9；最终 main HEAD 以 git ls-remote 现读为准（当前同为 87ee246）
> ```

## TL;DR

2026 年 12 月，我们把一个长寿命 agent 仓库的发布门禁重建为**一个内核、一层 profile、一组只读数据探针**，并以 **shadow-only** 方式上线：门禁真实执行、产出可审计 artifact，但**不是 required check、不阻断合并**（enforce 仍未启用）。这次工作暴露的失败模式不是“模型不够聪明”，而是四类假绿：

1. **自证**：控制面从候选树读取自己的判据；候选可以改 policy、改 workflow、改 required contexts，然后批准自己。
2. **观测失真**：shadow 步骤 `exit 0` 掩盖了 gate 的 `rc=2`/崩溃；同名 required check 由候选推送伪造出 `success`。
3. **历史与隐私**：为“检测真实姓名”而把姓名/无盐摘要放进公开仓；修了 HEAD 却把旧值留在可达历史里。
4. **审计停不下来**：单会话一次“0 P0/P1”被多模型红队推翻；随后每轮又找出新的 P1（直到把“无法分界”一律按 P1 才算收敛）。

最终交付的边界是诚实的：**shadow-only 的代码/控制面 P0/P1 清零并全绿（最终代码基线 `87ee246`；迭代13 关闭 v1.19 的 14 条 P1，迭代14 关闭 v1.21 的 15/19（2 部分/2 backlog），迭代15 修复 v1.22 的 P1-A/P1-B/P2 及残余清零（B7/B9/B10/B11/B13/B14/B8 已关闭），迭代16 修复 C1–C6/P2/CI 修复项，迭代17 修复 R17-01…R17-09 + Fix3 + Fix4，迭代18 清残（gitleaks 两条精确 regex allowlist、TEST_BASELINE 复跑、CI artifact 回读、release-facts 单一机读源、CONTROL_EXTRA 收口）；clean-env runner 两轮 54/49/0/5；平台残余（required `ci_contract` 候选代码/F01/F04/F06/F10、33 fixture-missing、`ci_boundary` 124 不在 54 runner、历史路径不 rewrite、P2-2 缺 marker 记 unverified、PR 上游 #173487 OPEN/CHANGES_REQUESTED）如实披露；enforce 未启用**

## 1. 目标与硬边界

门禁要回答的问题只有一个：**这次提交相对一个不可被候选篡改的锚，是否满足已声明的契约？** 因此设计的第一原则不是“多查几条”，而是：

- 锚必须来自受保护 ref 的服务端事实：PR 用 `pull_request.base.sha`，push 用 `event.before`，release 用上一个稳定 tag；拒绝 `anchor == HEAD`，要求严格祖先（自锚 rc=2）。
- 控制面（policy/profile/runner/checks）只从锚处读取；候选 head 只作为**只读数据**：`--subject <readonly data dir>`，base 工具执行，subject 不进 `sys.path`，候选代码不执行。
- 唯一 verdict：`max_severity` / 顶层退出码契约 `0/1/2`（ERROR/超时折叠为 UNVERIFIED rc=2）；缺输入、未知 key、空 scope、无 adapter 一律 fail-closed，不把“没查”当 PASS。
- CI 信任只认显式入口：`--ci-trusted` / `GATE_CI_TRUSTED=1` 精确字面；`GITHUB_ACTIONS` 环境变量**不再授信**，仅用于切换 event provider，未授信 rc=2；签名 tag 用 `verify-tag --raw` 的 VALIDSIG 完整 40/64-hex 指纹精确匹配。
- 契约声明化：`gate-manifest`（33 项，10 个 check 模块）+ 自动 registry/lock；CI 矩阵、profile checks、外部证据和 advisory 分开；**required.checks 才阻断**，advisory 不冒充阻断。
- 豁免（waiver）只能由 base 的 `GATE_ANCHOR_SHA` 或 `--local-dev + HEAD~1` 读取；owner 必须在 `governance.owners`；缺 base、旧祖先、自签、无关 target 全部拒绝。
- 影子不是第二套门禁：`--shadow` 是同一个内核的开关（`--mode pr|push-main --shadow` 在 artifact 里附 `shadow` 块；`--mode shadow` 为本地 report-only 模式，自锚单 run、不追加 context item）；不是 required、不阻断；enforce 需单独平台决策。
- 豁免粒度收窄到 token：`kernel_shape_neutral` 不再整文件豁免（迭代12 的三文件显式排除已废止），改为 token 级 allowlist（8 个 file-token 对 / 58 处字符串常量；docstring/dict key 也全扫），夹具 N0–N7 锁口径。

## 2. 哪些假绿被真实抓到

| 失效模式 | 现象 | 处置 |
|---|---|---|
| 候选自证 | 同 PR 改 policy / workflow 会弱化自己的判据 | 控制面/锚读 base；候选只读数据 |
| 新增文件逃逸 | 只存在于候选 head 的文件绕过 judge 视图 | `_prune_to_tracked` 用候选 head 的 tracked 列表；`materialize(head_sha)` |
| 空 result 仍绿 | `set +e ... exit 0` 下 python 崩溃/空 artifact 也是 success | 校验 `/tmp/gate_result.json` 非空、可解析、`rc∈{0,1,2}` 且与进程 rc 一致；缺失/损坏 exit 1；artifact `if-no-files-found: error` |
| 探针扫错树 | name-hygiene probe 用 control 的 `ROOT` 扫 base，候选 head 未检查 | probe 显式传 judge root；base 代码、候选数据 |
| required 缺关键 job | 名称卫生只在 full/evidence，但 required 只列 portable/secrets | 保护集合扩为 6 个 required contexts：portable 3.10/3.11/3.12、secrets、full、evidence（仍不是 gate 的 enforce） |
| 密钥过宽 | CI secret 放 workflow/job 顶层，第三方 action 也可读 | 仅 `make ci` / `make evidence` 两个 step 注入；shadow 仅 gate.yml 自身需要时白名单该 key |
| 公开仓真名 | 别名表/部署字面量以明文进 profile，旧历史已公开 | 明文别名与旧示例移除；仅 hash/HMAC 别名；工作树已清；历史提交曾含旧家目录字面，不 rewrite，已在 KNOWN_LIMITS 披露 |
| 无盐摘要 | `sha256(name)` 对 2 字姓名可暴力还原 | 改为 keyed `hmac-sha256:<len>:<hex>`；key 只在 CI secret/本地 env；加 **canary**，无 key/错 key/轮换 key 都 rc=2，不静默 0 命中 |
| 环境变量授信 | 伪造 `GITHUB_ACTIONS=true` 就能让门禁信 CI 上下文 | 只认显式 `--ci-trusted` / `GATE_CI_TRUSTED=1`；`GITHUB_ACTIONS` 只切 event provider，未授信 rc=2 |
| kernel 整文件豁免过宽 | 三文件整文件排除会让同文件里其余 job 名/slug 逃检 | token 级 allowlist（豁免降为 token，docstring/dict key 全扫；N0–N7 夹具） |
| CI 契约缺项=过 | `ci_contract` 期望集合手工维护，漏项仍绿；FAIL 行被 `UNVERIFIED(name-key)` 吞 | 期望集合由 `ci_entry.STEPS`/`evidence.ITEM_TABLE` 单一推导 + 多重集闭合；runner 分类真实 FAIL/rc=1 优先，仅整行 `UNVERIFIED(name-key)` 且无 key 才 unverified |
| 文档反向 | 文档仍写“码点/旧历史例外/无需 key” | 文档随实现改（迭代12 T12-7、迭代13 B7/B7fix 独立文档轮再校正计数与命令路径）；残余死引用/P2 列表留档，不冒充已清 |

平台层仍有四类**不能靠代码修**的问题：同名 required check 可由候选推送伪造（F01）；required contexts 来自候选可改的 `ci.yml`（F04）；solo-owner 在没有第二 reviewer 的情况下需要临时保护窗口（F06）；首次 push 的平台行为（F10）。因此本仓的答案是：**不启用 enforce**，把影子产物和证据交出来，等平台机制决定。

## 3. 可复跑的契约与证据

以下数字均在最终代码基线 A9 `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`（短 `87ee246`；322 commits over `6774267`；329 commits；tracked 516）上实测/主控回显（2027-01-02）；`git ls-remote` 与 CI/保护回读由本文作者复验（2027-01-02）：

- **selftest 53 个模块 + 聚合 = runner total=54**；clean-env runner 两轮（A5 上 563.2s / 563.1s）：`total=54 pass=49 fail=0 unverified=5`（`name_key=5`, `fixture_missing=0`）；A9 CI full 同为 `54/49/0/5`。tracked **516**（514→516）；manifest **33/10 OK** rc0；`quality_checks --assert-debt` **210/0** rc0（带 baseline RC0、不带 RC1）；`ci_checks` **15/15**（需完整 40-hex 锚，如 `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5` 或 `ca46ce363a1cc27263f84cc4a8daed35880e8e26`；短 SHA 拒）；`t12_5` **124/124**（干净/可信 env）；`t16b1` **35/35**；`t12fix4_anchor` **34/34**；`r17b3` **16/16**；`t7c2` **15/15**；`t13b1` **46/46**；`t13b3` **27/27**。
- **第三方矩阵（R17-06 预算单源）**：默认预算单源 `TIMEOUT=300s`：`total=54 pass=16 fail=0 unverified=38`（5 name-key + 33 fixture-missing）rc0；SUMMARY/rc/计数一致。
- **隐私（R17-05）**：`TOTAL 0 / SCANNED 516 / tracked=516 / skipped=0`；verdict **unverified**（`human_names off`，rc2）——二进制/`skipped>0` 不得被 human-only UNVERIFIED 接收。
- **可移植性字面量**：scanned=380 literals=12 hits=0 rc0。
- **攻击面（R17-04）**：rows=25 tested=25 envs=44 rc0（`--root` 全走被审根：policy/HEAD/表/`git show` + 双根回归）；trustroot RC0（`scan_roots` 参数化，R17-09）。
- **GateManifest** 33 项、10 个 check 模块，`python3 -m tools.gate.manifest --check` → `MANIFEST-CHECK OK` rc0；声明集合 = 实际执行集合 = CI 集合；`lock` 与 `HEAD` 一致。
- **CI（复验回读）**：run `53169104020`（headSha=`87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`）**6/6 completed success**（`portable` 3.10/3.11/3.12、`secrets`、`full`、`evidence`）；gate-shadow run `53169104036`（同 SHA）completed success；分支保护 6 个 required contexts / strict / enforce admins / reviews=1（仍不是 gate 的 enforce）。最终 main 以 `git ls-remote` 现读为准：2027-01-02 为 `HEAD`=`refs/heads/main`=`87ee246`（329 提交；docs-only D3 若落地则为 330 提交/323，正常 double-anchor）。
- **质量**：`quality_checks.py --assert-debt` → files=210 grandfathered=0 hard_fail=0 rc0；`DEBT now=0 baseline=0`；没有通过改阈值/加 `noqa` 凑绿。
- **PR 契约自测**：`python3 tools/pr_gate_checks.py --selftest` → `ALL PASS` rc0；`ci_checks` 15/15 rc0。
- **攻击面电池**：`python3 tests/generalization/attack_battery.py --tree . --gate` → rc0（本轮不引用具体行数）。
- **基线**：`docs/TEST_BASELINE.md` 在 A9 由 `gen_baseline.py` 复跑刷新；`python3 tools/gen_baseline.py --check` → **RC0**（`SUMMARY pass=1 fail=0 unverified=0 skip=20 of 21 checks`；legacy 9/0/0、contracts 9/0/9、pkgtests 96/0/9、cases 31/0/3 of 34；rc=0 双环境）。
- **名称卫生**：`python3 tools/check_name_hygiene.py` 在无 `GATE_NAME_ALIAS_KEY` 时 fail-closed rc2；alias 是 HMAC 条目 + canary；错误 key/无 key 都是 rc2。
- **影子产物**：`gate_result.json` 含 mode/head/anchor/counts/items；`rc=2` 的 UNVERIFIED 项如实保留，不折成 PASS；shadow 工作流成功不等于 gate PASS，两者在文档和报告中分开写。
- **旧错误数字修正**：`e368b9c`/`3b96ff5` 锚与 512/53/48/107/209/37/32 均为历史口径（迭代16 及更早），迭代17 口径 514/54/49/124/210/38/33 → 当前口径 516/54/49/124/210/38/33。
- **gitleaks（R18-A）**：`.gitleaks.toml` allowlist = 两条精确 regex：`t12-5-synthetic-fixture-key`、`NEVER_PRESENT_ALIAS_16S3`（不再整文件路径豁免）；`gitleaks git` 全历史 → **no leaks**；CI `secrets` 上传 `gitleaks-results.sarif`（run `53153894381`），artifact 字节回读：zip 6780B（digest `sha256:e04131b8…`）→ `results.sarif` 45825B，sha256 `f1cc1fc5bf34d5e9643655ac6480ff4681e27aa9c2c639f03067fc7ea8595e3d`；无其它 gate artifact。
- **单一机读事实源（R18-B）**：`tools/release_facts.py` + `release-facts.json` + `make release-facts-check`（`--check` RC0，2027-01-02 于 A9 树实测）；`release-facts.json`：tracked 516、selftest_modules 53、runner_total 54、manifest_items 33、quality 210/0、snapshot_digest `1e1fef01…`、schema `release-facts-1`；`.gitleaks.toml` 与 `release-facts.json` 均已入 `CONTROL_EXTRA`（R18-C1）。


复跑（有 `GATE_NAME_ALIAS_KEY` 时；没有 key 的名称检查会 fail-closed rc2）：

```bash
git clone https://github.com/ohtokaah-sys/qing-plugins.git
cd qing-plugins
git checkout 87ee246e3831b3e7a6f5afbd0340e71dbd5acea5  # 代码基线 A9；最终 main HEAD 以 git ls-remote 现读为准
# 先在本地 shell 或 CI secret 中设置 GATE_NAME_ALIAS_KEY（不写入仓库）
python3 -m tools.gate.manifest --check
python3 tools/check_name_hygiene.py
python3 tools/quality_checks.py --root . --baseline tools/quality_baseline.json \
  --thresholds tools/quality_thresholds.json --assert-debt
python3 tools/gen_baseline.py --check
python3 tools/release_facts.py --check
make release-facts-check
python3 tools/pr_gate_checks.py --selftest
python3 tests/generalization/attack_battery.py --tree . --gate
make third-party-matrix
```

## 4. 审计方法本身也需要契约

我们不再接受“一次单会话审完，0 P0/P1，所以发布”。最终采用：

- 多个独立会话并发，每个会话绑定**一个**模型；内网模型可看本地只读审计，外网模型只收脱敏包（`sanitize_accept.sh --strict` RC0；无密钥/内网地址/未脱敏原文）。
- 模型失败、超时、content 为空如实记为“无模型意见”，**不算通过**；模型意见只是参考，由本地证据复核。
- 收敛判据：**P0/P1 清零；P1/P2 无法分界一律算 P1；多数有效模型认为只剩 P2 才继续**。每轮发现先转成变异用例，再修；修完重跑并复查。
- 审计 clone 必须是**干净 clone**；旧 clone 的 dangling 对象/旧 refs 不能当 public 历史（这次真的因此一度误报旧 blob，后来用干净 clone 纠正）。
- 隐私按「最干净」处理：修 HEAD 不够；公开历史里的旧摘要/旧提示/merge 作者同样处理。旧仓改名 private archive 保留审计轨迹，新仓重建后提交身份如实统计（基线 A9 `87ee246` 共 329 提交：244 条 `ohtokaah-sys` + 83 条 `ohtok`（两类提交邮箱均为 GitHub noreply）+ 2 条 `qing@local`（本地证据身份，policy `allowed_emails` 已声明）；不再称「全部 noreply」；提交数以 `git rev-list --count HEAD` 现读）。

### 4.1 与《大一统审计方法论》v1.19（迭代13 预审基线）对齐

- **证据分级 E1–E5**：E1 逐字可 grep/可复算、E2 图证、E3 未落字声称、E4 推定、E5 撤回。本文数字按 E1 口径（命令与 rc 可复跑）；未复跑项标“未核对”，模型意见不进事实段。
- **五道关定级**：判据成立、证据等级够（P0 需 E1）、锚点可核、证据充分性、无红队异议（有异议的 P0 降“待核”）。本文不把未复跑项写成已验证。
- **三门口令 + rc 语义**：文档门 `doc_gate` rc=71、`g4_check` rc=72、`consistency_check` rc=73（与复核 1–12 的 rc 不撞号）；本次 qing 的 md 的 doc_gate 已过。
- **DQ-Gate G1–G6**：G1 元数据/版式、G2 术语、G3 引用、G4 投影对齐、G5 全格枚举（人工）、G6 并入裁决；G6 是“并入汇总”（DQ-Gate 章），不取代方法论第 3.3 / 3.4 / 12.2 / 12.3 节；门禁自证记录用“命令×配置×结果”留痕。
- **代码模式与 STALE**：代码模式 `page=C` + `loc=path:line`、指纹=commit sha，commit 变即作废；因此本文钉死代码基线 A9 `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`（短 `87ee246`）作为数字锚；最终 main HEAD 以 `git ls-remote` 现读为准（2027-01-02 同为 `87ee246`；若有基于 A9 的 docs-only 提交 D3 则为 double-anchor）。
- **迭代13 T/P/S/C 改动（预审 14 条 P1 全部关闭）**：T（信任/锚）显式 `--ci-trusted`/`GATE_CI_TRUSTED=1`、`GITHUB_ACTIONS` 不授信、VALIDSIG 完整指纹、`anchor_provider` 单锚；P（policy）YAML-only 回退单源 + `ci_entry --profile DIR` 不再误当 policy 名 + kernel `policy_shape` 同源编译；S（扫描面）`kernel_shape_neutral` 豁免降为 token 级 allowlist、docstring/dict key 全扫、test/selftest/fixture 豁免保留、N0–N7 夹具；C（契约闭合）`ci_contract` 期望集合单一推导 + 多重集闭合、runner FAIL/UNVERIFIED 分类、`ci.yml` full/evidence step `timeout-minutes: 35`；D（确定性）`tools/gate/timeouts.py` 单一常量表（`data_subject` 外层 1260s=7×120×1.5）、顶层 rc 契约 0/1/2、进程组 SIGKILL 回收；B3 夹具更名 `t13b3_yaml_only_selftest.py` 并纳入全量 runner；B4 keyed `control_diff` 增控制面 digest 探针（改 policy/overlay/控制面 → rc=2 `control-plane-change`）；B7fix 把 `KNOWN_LIMITS*.md` 纳入 `is_neutral_doc` 白名单（根目录未知 .md 仍 non-neutral）。

这不是“审计到没有发现问题”，而是：**在明确范围（shadow-only）内，已知 P0/P1 清零、每条发现都有证据与夹具、剩余 P2 与平台残余有账，才允许停。**

### 4.2 迭代14（B1–B6，预审 v1.21 残余披露）

- **B1（执行闭合）**：聚合 selftest 纳入 51 模块 runner（不再 ImportError 逃逸）；runner 与 `data_subject._probe` 超时用进程组 SIGKILL 回收（不留孤儿），失败按真实 rc 分类。
- **B2（隐私）**：`privacy_scan` 不再排除自身扫描的路径（修复「公开树真实旧家目录字面被自排除 → TOTAL 0 假绿」）；迭代16 复测为 TOTAL 0 / SCANNED **512** / tracked=512 / skipped=0，verdict unverified（`human_names=off`，rc2）；旧口径 498/497 已作废。
- **B3（单锚）**：`anchor_provider` 拒绝自锚（`anchor == HEAD` 在直接调用路径也 rc=2），provider 语义与 event 一致。
- **B4（红绿语义闭合）**：空 items / SKIP 不得为绿；超时不得降级为 advisory；`ci_entry` 的 anchor-unverified 路径闭合（需显式授权改红绿语义）。
- **B5/B5fix（文档与披露）**：事实账本、密钥注入矩阵、trustroot policy 声明、隐私披露；B5fix 为 docs-only 终态修正（4 个 md，+59/-27），把中间口径统一到最终值。
- **B6（快照）**：CI 期望集合由 base 侧快照最小闭合，候选不能自证；快照无外部锚仍是 P2（见残余）。
- **预审 v1.21 结果**：P0=0；19 条 P1 中 15 条关闭、2 条部分关闭、2 条 backlog。残余如实披露：YAML-only 的 `env_policy`/`attack_surface` 仍 rc2；`--profile` 仅 blackbox；第三方 39/50；base 快照无锚（P2）；`ci_boundary` 66/66 不在 51 runner 内；`t12fix4f` 并发子步存在超时波动。

### 4.3 迭代15/残余清零（4be15e7，243 commits）——历史节（数字为迭代15 口径；最终口径见 §4.4）

- **B7 TMPDIR 已修**：默认 `TMPDIR` 即全量 `51/46/0/5`（P2-new 关闭；不再要求 TMPDIR=/tmp）。
- **B9 YAML-only 已修**：`env_policy`/`attack_surface` 不再直读 `gate-policy.json` → rc2。
- **B10 `--profile` 已修**：主链 10 步消费（`ci_checks`/`name_hygiene`/`manifest_check`/`privacy_scan`/`declarations`/`attack_surface`/`trustroot_gate`/`gate_selftests`/`portability_literals`/`meta_r3`）；无 `profile-unconsumed`；`generalization/attack_battery` 不是 policy 消费者。
- **B14/B8 已关闭**：base 快照权威 + base ledger `snapshot-change` 批准 + push `before` 锚；无锚仅显式 `--local-dev`；记录 W `fd7a1ed` / F `34509ca`。
- **B11/B13 第三方矩阵**：51 selftests：**pass=15 fail=0 unverified=36**（5 name-key + 31 fixture-missing，已披露）；`qing@local` 已加入 policy `allowed_emails`（B11 两 commit 身份；evidence identity 修复）。**再前进 `4be15e7`（243 commits）**：修 portability 从 allowed_emails 派生 `qing` 造成 61 命中——`check_portability_literals` 跳过 `@local` 身份；重生成 snapshot/lock；t12_5 82/82、t12fix8 15/15。
- **计数**：tracked 508；quality 207/0；t12_5 82/82；t4b2 16/16；t4c2 22/22；t7c2 15/15；t12fix4f 16/16；t12fix6b 37/37；t12fix9 12/12；t13b1 32/32；t12fix8 15/15；t4b4a 22/22；ci_checks 15/15。
- **仍为残余/未启用**：enforce 未启用；平台 required `ci_contract` 本身是候选代码（不能自证）、F01/F04/F06/F10 平台残余；第三方 31 fixture-missing（unverified，已披露）。
- **预审 v1.22**：P1-A/P1-B/P2 及本轮残余（B7/B9/B10/B11/B13/B14/B8）已修/关闭。

### 4.4 迭代16（e368b9c，281 commits；C1–C6 + P2 + CI 修复）—— 历史节（数字为迭代16 口径；最终口径见 §4.6）

- **C1 快照绑定**：`snapshot-change` 必须 `target_digest` 精确绑定（迭代16 快照摘要 `ca2dc789…`，W `4e3b6fd`）；迭代15 无摘要快照记录已无效；base 锚必须 40-hex、非 HEAD、严格祖先。
- **C2 空壳与分类**：manifest discovery 捕 `BaseException`/`SystemExit` 空壳 fail-closed；runner 结构化 unverified（`fixture-missing` 不得被 `name-key` 吞）；`ci_entry` 外层步级超时 + 进程组回收。
- **C3 扫描面**：privacy 全 tracked（不再扩展名白名单；`setup.cfg` 等纳入；不可解码/二进制显式 SKIPPED；维度 unverified 进顶层 verdict）；portability `@local` 精确 token。
- **C4 根上下文**：`data_subject`/`attack_surface` 锚上下文用被审根。
- **C5 profile 端到端**：`--profile` 端到端（`t13b3` 27/27）。
- **C6 第三方矩阵脚本化**：`make third-party-matrix` / `tools/gen_third_party_matrix.py` rc0：total=53 pass=16 fail=0 unverified=37（5 name-key + 32 fixture-missing）。
- **P2**：`CONTROL_EXTRA` 加 `KNOWN_LIMITS.en.md`；blackbox no-key→unverified；`--local-dev` CLI；`GATE_ALLOW` 留痕；evidence 预算派生；`--only` 空集 rc2；regenerate 文案。
- **CI 修复**：`.gitleaks.toml` 仅路径 allowlist `t16s3` 合成夹具（当前文件运行时拼接）；`t12fix4_anchor` commit-tree 固定 fixture 身份；evidence `_ci_unverified_marker` 按步骤分节只认结构化 reason。
- **身份口径纠正**：基线 `e368b9c` 共 288 提交：203 条 `ohtokaah-sys`（GitHub noreply 提交邮箱）+ 83 条 `ohtok`（GitHub noreply 提交邮箱）+ 2 条 `qing@local`（本地证据身份，policy `allowed_emails` 已声明）（policy `allowed_emails` 已声明）；不再称「全部 noreply」。
- **文档纠错**：SCANNED 512、quality 209/0、205/207 已消、私有 handoff 路径移除、`DSH_kaah`→`<workspace>`、旧家目录/历史路径不 rewrite 如实披露、B8 新口径。
- **残余（如实披露）**：required `ci_contract` 候选代码（F01/F04/F06/F10）；enforce 未启用 / shadow-only；32 fixture-missing；`ci_boundary` 107 不在 53 runner；历史含 `/home/<user>/<workspace>/...` 与 `/tmp/r15b11b/acme_tp`（不 rewrite）。

### 4.5 迭代17（A7 85322a5，321 commits；R17-01…R17-09 + Fix3 + Fix4）—— 历史节（数字为迭代17 口径；最终口径见 §4.6）

- **R17-01 v1→v2 兼容快照绑定**：v1→v2 兼容也须 base ledger 精确 `target_digest`；W `4a1cece` 的 R17-snapshot 摘要 `d13a454e…`，W2 `ca46ce3` 的 R17-snapshot-fix3 摘要 `1e1fef01…`；锚 A6 `0a9346d` / A7 `85322a5`。
- **R17-02 `os._exit(0)`/零输出 fail-closed**：registry discovery 隔离子进程；全部 19 个 plain 权威步骤加完成标记（rc=0 缺 marker → unverified）。
- **R17-03 CI 可信路径**：禁用 `GATE_ALLOW_NO_BASE_SNAPSHOT` 与 `--local-dev`（`ci_contract` 内层 + `ci_entry` 过滤 `GATE_ALLOW`）。
- **R17-04 `attack_surface --root`**：policy/HEAD/表/`git show` 全走被审根 + 双根回归。
- **R17-05 privacy**：二进制/`skipped>0` 不得被 human-only UNVERIFIED 接收。
- **R17-06 矩阵预算**：默认预算单源 300s（`TIMEOUT`）+ SUMMARY/rc/计数一致性。
- **R17-07 profile 守卫**：从 consumer 声明派生（`gate_selftests` 移出）。
- **R17-08 docs 事实**：CI 绿 / `--assert-debt` 带 baseline RC0、不带 RC1 / `GITHUB_ACTIONS` 文案 / fresh-clone 前置 / 套数。
- **R17-09 trustroot**：`scan_roots` 参数化。
- **Fix3**：`t12_5` 测试入口隔离 ambient `GATE_CI_TRUSTED`。**Fix4**：全部 plain 权威步骤完成标记。
- **计数**：tracked 514；runner total=54（53 selftests + 聚合）；`54/49/0/5`；`t12_5` 124/124；`t16b1` 35/35；`t12fix4_anchor` 34/34；`r17b3` 16/16；`t7c2` 15/15；`t13b1` 46/46；`t13b3` 27/27；quality 210/0 rc0；manifest 33/10 OK；`ci_checks` 15/15；privacy TOTAL 0 / SCANNED 514 / tracked=514 / skipped=0（verdict unverified，rc2）；portability 379/12/0；attack_surface 25/25 envs 44；trustroot RC0；第三方矩阵 54/16/0/38 rc0（5 name-key + 33 fixture-missing）。
- **CI（复验）**：run `53148201030`（headSha A7）6/6 completed success；shadow `53148200981` success；保护 6 contexts / strict / enforce / reviews=1。
- **残余（如实披露）**：required `ci_contract` 候选代码 F01/F04/F06/F10；enforce 未启用 / shadow-only；33 fixture-missing；`ci_boundary` 124 不在 54 runner；历史 `/home/<user>/<workspace>/...` 与 `/tmp/r15b11b/acme_tp` 不 rewrite。
- **旧错误数字修正（迭代17 口径）**：`e368b9c`/`3b96ff5` 及 512/53/48/107/209/37/32 为历史；迭代17 口径 514/54/49/124/210/38/33 → 迭代18 口径 516/54/49/124/210/38/33。

### 4.6 迭代18（A9 87ee246，329 commits；清残）

- **R18-A gitleaks allowlist 窄化**：`.gitleaks.toml` 由整文件路径豁免改为两条精确 regex（`t12-5-synthetic-fixture-key`、`NEVER_PRESENT_ALIAS_16S3`）；`gitleaks git` 全历史扫描 → no leaks。CI `secrets` job 上传 `gitleaks-results.sarif`（run `53153894381`），artifact 字节回读：zip 6780B（digest `sha256:e04131b8…`）→ 解包 `results.sarif` 45825B，sha256 `f1cc1fc5bf34d5e9643655ac6480ff4681e27aa9c2c639f03067fc7ea8595e3d`；仅此一份 SARIF artifact，无其它 gate artifact。
- **R18-A TEST_BASELINE 复跑**：`docs/TEST_BASELINE.md` 在 A9 复跑刷新；`python3 tools/gen_baseline.py --check` → RC0（`SUMMARY pass=1 fail=0 unverified=0 skip=20 of 21 checks`；legacy 9/0/0、contracts 9/0/9、pkgtests 96/0/9、cases 31/0/3 of 34；rc=0 双环境）。
- **R18-B 单一机读事实源**：`tools/release_facts.py` + `release-facts.json` + `make release-facts-check` 引入；`python3 tools/release_facts.py --check` → RC0（A9 树，2027-01-02 实测）；`release-facts.json` 记 tracked 516、selftest_modules 53、runner_total 54、manifest_items 33、quality 210/0、snapshot_digest `1e1fef01…`、schema `release-facts-1`。
- **R18-C1 CONTROL_EXTRA**：`.gitleaks.toml` 与 `release-facts.json` 入 `CONTROL_EXTRA`（根文件进 context）；A8 `fb1fe5f`（319/326）CI full 因 release-facts 根文件 mixed 报错 → 修正后锚 A9 `87ee246`（322/329）。
- **计数（A9 实测/主控回显，2027-01-02）**：tracked **516**（514→516）；runner total=54（53 selftests + 聚合）`54/49/0/5`；`t12_5` 124/124；`t16b1` 35/35；`t12fix4_anchor` 34/34；`r17b3` 16/16；`t7c2` 15/15；`t13b1` 46/46；`t13b3` 27/27；quality 210/0 rc0；manifest 33/10 OK；`ci_checks` 15/15；privacy `TOTAL 0 / SCANNED 516 / tracked=516 / skipped=0`（verdict unverified，rc2）；portability 380/12/0 rc0；第三方矩阵 `54/16/0/38` rc0（33 fixture-missing + 5 name-key）；snapshot 摘要 `1e1fef01…`。
- **CI（复验回读，2027-01-02）**：run `53169104020`（headSha=`87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`）**6/6 completed success**（`portable` 3.10/3.11/3.12、`secrets`、`full`、`evidence`）；gate-shadow run `53169104036`（同 SHA）completed success；分支保护 6 个 required contexts / strict / enforce admins / reviews=1（仍不是 gate 的 enforce）。`git ls-remote` 现读 `HEAD`=`refs/heads/main`=`87ee246e…`（329 提交）；若 docs-only D3 落地则为 330 提交 / 323 over `6774267`（正常 double-anchor）。
- **残余（如实披露）**：平台 F01/F04/F06/F10；enforce 未启用 / shadow-only；33 fixture-missing；`ci_boundary` 124 不在 54 runner；历史路径 `/home/<user>/<workspace>/...` 与 `/tmp/r15b11b/acme_tp` 不 rewrite；P2-2 缺完成 marker 的步骤记 `unverified`（非 `pass`）；上游 PR #173487 OPEN/CHANGES_REQUESTED。
- **旧数字修正**：迭代17 口径 514/54/49/124/210/38/33 → 当前 516/54/49/124/210/38/33；`514` 只作迭代17 历史。


## 5. 限制与未证明的事

- **enforce 仍未启用**；F01 同名 required check 伪造、F04 候选可改 required contexts、F06 solo-owner 窗口、F10 首次 push 平台行为仍是残余；“shadow 绿”不等于“合并被门禁阻断”。迭代18 残余见 §4.6（required `ci_contract` 候选代码、33 fixture-missing、`ci_boundary` 124 不在 54 runner、历史含 `/home/<user>/<workspace>/...` 与 `/tmp/r15b11b/acme_tp`（不 rewrite）、P2-2 缺 marker 记 unverified、上游 PR #173487 OPEN/CHANGES_REQUESTED）。
- 未证明“任意仓库/任意语言”：Python + 最小 shell adapter 之外的 JS/Go 等无 adapter 会返回 `UNVERIFIED(no-adapter-for:)`；portability 矩阵只把实测过的格子记为 tested。
- 名称卫生的 key 在 CI secret/本地 env；公开 fork PR 没有 secret 时该检查 fail-closed（UNVERIFIED），不能把这种 UNVERIFIED 当成 PASS。
- shadow 工作流与 CI 并发启动时，外部 contexts 可能因竞态为 UNVERIFIED；这是影子观测的已知语义，不把它折成通过。
- 模型审计不是数学证明；多数意见也会错，最终仍需本地可复跑证据与人工判断。文中所有数字都以最终仓库的命令回显为准；未复跑的数字不写成已验证。
- 残余（如实披露）：legacy `tools/release_gate_policy.py` 自有解析路径与 `gen_declarations`/`check_name_hygiene`/`pr_gate_checks` 文本直读 `release-gate.policy.yaml` 保留；`kernel_shape_neutral` 保留 test/selftest/fixture 文件豁免；无 key 环境 5 个 selftest 仍为 `UNVERIFIED(name-key)` rc=2（fail-closed）。详见 `KNOWN_LIMITS.md` 迭代13 节。
- 残余 P2：`yaml13` golden fallback 未测；`ci_entry` 全链本轮未复跑；`P1-17` alive_probe 仅限无第三方依赖路径；shadow early-exit 的 context 为空。

## 参考

- 仓库：<https://github.com/ohtokaah-sys/qing-plugins>（本文对应代码基线 commit `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`（A9）；最终 main HEAD 以 `git ls-remote` 现读为准，2027-01-02 为 `87ee246`）
- 工作树已清；历史提交曾含旧家目录字面，不 rewrite，已在 KNOWN_LIMITS 披露。
- 相关上游条目 PR（Hermes 插件目录，公开）：<https://github.com/NousResearch/hermes-agent/pull/173487>