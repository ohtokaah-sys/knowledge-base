# Self-Evidence and False Green in Release Gates: A Reproducible Shadow-Only Kernel Contract

> The Chinese version is the normative source: [release-gate-self-evidence-zh.md](release-gate-self-evidence-zh.md). This article states only what can be re-run from the public repository and CI readbacks; model opinions, disabled enforcement, and unmeasured generalization are not presented as conclusions.
>
> **This article corresponds to qing-plugins commit `4be15e786c2f75e7cb2d41438663afe9ab6e6231`** (short `4be15e7`; pushed to remote main — `gh api git/ref/heads/main` readback; 243 commits relative to `6774267`, compare `6774267...4be15e7` ahead_by=243). Iteration-13 structure: code `deb357b` (B1–B6) + B3fix `34392dd`/`deb357b` + docs `f0929a3` + B7fix `ff7e3f0`/`965b6a4` + `3e056e5` (docs-only). Iteration-14: B1 aggregate selftest in runner + process-group timeout reaping, B2 privacy scan no self-exclude, B3 single anchor `anchor_provider`, B4 red-green closure, B5/B5fix docs disclosure, B6 CI expected set base-side snapshot closure. Iteration-15 residual-zero final: **B7 TMPDIR fixed** (default TMPDIR full run 51/46/0/5; P2-new closed), **B9 YAML-only fixed**, **B10 `--profile` consumed by 10 main-chain steps** (ci_checks/name_hygiene/manifest_check/privacy_scan/declarations/attack_surface/trustroot_gate/gate_selftests/portability_literals/meta_r3; no profile-unconsumed; generalization/attack_battery is not a policy consumer), **B14/B8 closed** (base snapshot authority + base ledger `snapshot-change` approval + push `before` anchor; no-anchor only via explicit local-dev; records W `fd7a1ed`/F `34509ca`), **B11/B13 third-party matrix** (51 selftests: pass=15 fail=0 unverified=36 = 5 name-key + 31 fixture-missing); `trustroot_env_policy` registers `policy_override.py`/`ci_contract.py`; `qing@local` added to policy `allowed_emails` (B11 commit identities; evidence identity fix). **Advanced to `4be15e7` (243 commits)**: fixes portability deriving `qing` from allowed_emails causing 61 hits — `check_portability_literals` skips `@local` identities; snapshot/lock regenerated; t12_5 82/82, t12fix8 15/15. Docs wording: code baseline `4be15e7`, final HEAD may be docs-only `D` (normal double-anchor).
>
> To re-run, check out that commit first (local clone example; after it is pushed you can also `git fetch origin <sha>`):
>
> ```bash
> git clone https://github.com/ohtokaah-sys/qing-plugins.git
> cd qing-plugins
> git checkout 4be15e786c2f75e7cb2d41438663afe9ab6e6231
> ```

## TL;DR

In December 2026 we rebuilt the release gate of a long-lived agent repository as **one kernel, one profile layer, and a set of read-only data probes**, and shipped it **shadow-only**: the gate really runs and produces an auditable artifact, but it is **not a required check and does not block merges** (enforcement is still not enabled). The failures we found were not "the model was not smart enough". They were four kinds of false green:

1. **Self-approval**: the control plane read its own criteria from the candidate tree; the candidate could edit policy, workflow, or required contexts, then approve itself.
2. **Observation distortion**: the shadow step's `exit 0` masked gate `rc=2`/crashes; a same-name required check was spoofed to `success` by a candidate push.
3. **History and privacy**: names and unsalted digests were committed to a public repository to "detect real names"; HEAD was fixed while old values remained reachable in history.
4. **Audit without stopping**: a single-session "0 P0/P1" was overturned by multi-model red-teaming; later rounds kept finding new P1s — until "cannot distinguish P1/P2" was treated as P1.

The final boundary is honest: **code/control-plane P0/P1 for shadow-only are cleared and green (final baseline `4be15e7`; iteration 13 closed all 14 P1 of v1.19, iteration 14 closed 15/19 of v1.21 (2 partial/2 backlog), iteration 15 fixed v1.22 P1-A/P1-B/P2 plus residual-zero (B7/B9/B10/B11/B13/B14/B8 fixed/closed); platform residuals disclosed (required `ci_contract` candidate code/F01/F04/F06/F10, 31 fixture-missing); enforcement not enabled

## 1. Goal and hard boundaries

The gate must answer one question: **relative to an anchor the candidate cannot tamper with, does this commit satisfy the declared contract?** So the first design principle is not "check more", but:

- The anchor comes from server-side facts on a protected ref: `pull_request.base.sha` for PRs, `event.before` for pushes, the previous stable tag for releases; `anchor == HEAD` is rejected and strict ancestry is required (self-anchor rc=2).
- The control plane (policy/profile/runner/checks) is read from the anchor only; the candidate head is **read-only data**: `--subject <readonly data dir>`, base tools execute, the subject never enters `sys.path`, and candidate code is not executed.
- One verdict: `max_severity` / top-level exit-code contract `0/1/2` (ERROR/timeout folded into UNVERIFIED rc=2); missing inputs, unknown keys, empty scope, and missing adapters are fail-closed. "Not checked" is never PASS.
- CI trust only accepts an explicit entry point: `--ci-trusted` / `GATE_CI_TRUSTED=1` exact literal; the `GITHUB_ACTIONS` environment variable is **no longer trusted** — it only switches the event provider, and without explicit trust the result is rc=2; signed tags require an exact match of the full 40/64-hex fingerprint from `verify-tag --raw` VALIDSIG.
- The contract is declared: `gate-manifest` (33 items, 10 check modules) plus automatic registry/lock; CI matrix, profile checks, external evidence, and advisories are separated; **only `required.checks` block**, advisories do not impersonate blocking.
- A waiver may only be read through base `GATE_ANCHOR_SHA` or `--local-dev + HEAD~1`; the owner must be in `governance.owners`; missing base, old ancestor, self-written, or unrelated targets are rejected.
- Shadow is not a second gate: `--shadow` is a switch on the same kernel (`--mode pr|push-main --shadow` adds a `shadow` block to the artifact; `--mode shadow` is a local report-only mode with a self-anchored single run and no appended context item); it is not required and does not block. Enforcement needs a separate platform decision.
- Exemptions narrowed to token level: `kernel_shape_neutral` no longer excludes whole files (the iteration-12 three-file explicit exclusions are retired), replaced by a token-level allowlist (8 file-token pairs / 58 string constants; docstrings and dict keys are also scanned), locked by fixtures N0–N7.

## 2. False greens we actually caught

| Failure mode | Symptom | Disposal |
|---|---|---|
| Candidate self-approval | Same-PR policy/workflow edits weaken the gate's own criteria | Control plane/anchor read from base; candidate is read-only data |
| New-file escape | Files present only in the candidate head bypassed the judge view | `_prune_to_tracked` uses the candidate head's tracked list; `materialize(head_sha)` |
| Empty result still green | Under `set +e ... exit 0`, a python crash/empty artifact is still success | Validate `/tmp/gate_result.json` is non-empty, parseable, `rc∈{0,1,2}` and equals process rc; missing/corrupt exits 1; artifact `if-no-files-found: error` |
| Probe scanned wrong tree | The name-hygiene probe used control `ROOT` and scanned base, not candidate head | Probe gets the judge root explicitly; base code, candidate data |
| Required missing key job | Name hygiene ran only in full/evidence, while required listed only portable/secrets | Protection expanded to six required contexts: portable 3.10/3.11/3.12, secrets, full, evidence (still not gate enforcement) |
| Secret too broad | CI secret at workflow/job level was readable by third-party actions | Inject only into `make ci` / `make evidence` steps; shadow whitelists the key only where gate.yml itself needs it |
| Real names in public repo | Alias/deployment literals were plaintext in profile; old history was public | Remove plaintext aliases/examples; only hash/HMAC aliases; working tree clean; historical commits once contained old home-directory literals, not rewritten, disclosed in KNOWN_LIMITS |
| Unsalted digests | `sha256(name)` for 2-character names is brute-forceable | Keyed `hmac-sha256:<len>:<hex>`; key only in CI secret/local env; **canary** means no key/wrong key/rotated key all produce rc=2, never silent 0 hits |
| Env-var trust | Forging `GITHUB_ACTIONS=true` was enough to make the gate trust CI contexts | Only explicit `--ci-trusted` / `GATE_CI_TRUSTED=1`; `GITHUB_ACTIONS` only switches the event provider, untrusted rc=2 |
| Whole-file kernel exemption too broad | Three-file exclusions let other job names/slugs in the same files escape the scan | Token-level allowlist (exemption reduced to tokens, docstring/dict keys scanned; N0–N7 fixtures) |
| Missing CI contract item = pass | `ci_contract` expected set was hand-maintained, so a missing item still went green; FAIL lines were swallowed by `UNVERIFIED(name-key)` | Expected set derived from `ci_entry.STEPS`/`evidence.ITEM_TABLE` single source + multiset closure; runner classifies real FAIL/rc=1 first, and only an entire `UNVERIFIED(name-key)` line without a key counts as unverified |
| Reversed docs | Docs still said "codepoints / old history exception / no key needed" | Docs updated with implementation (iteration 12 T12-7; iteration 13 B7/B7fix independent doc rounds re-synced counts and command paths); residual dead references/P2s are recorded, not called clean |

Four platform issues **cannot be fixed by code**: a same-name required check can be spoofed by a candidate push (F01); required contexts come from candidate-editable `ci.yml` (F04); a solo owner with no second reviewer needs a temporary protection window (F06); and first-push platform behavior (F10). Our answer is therefore: **do not enable enforcement**; publish the shadow artifact and evidence, and let platform mechanisms decide.

## 3. Reproducible contract and evidence

All numbers below were measured (or read back from the maintainer's run) on the final code baseline `4be15e7` (243 commits; docs updated to `4be15e7` in the following doc round) and, for historical notes, `deb357b`/`f0929a3`/`ff7e3f0`/`965b6a4`/`3e056e5`/`a05d86e`/`233441e`, 2026-12-30:

- **51 gate self-test modules** (50 `tools/gate/*_selftest.py` + aggregate selftest `tools/gate/selftest.py`); clean-env runner (default TMPDIR, B7 fixed): `total=51 pass=46 fail=0 unverified=5 timeout=0` (the 5 are expected no-key `UNVERIFIED(name-key)`). Tracked files: 508; manifest 33/10 rc0; `quality_checks --assert-debt` **207/0** rc0; `ci_checks` **15/15**; `t12_5` **82/82**; `t5c6` **11 (8 pass/3 unverified/0 fail)**; `t12fix6b` **37/37**; `t12fix9` **12/12**; `t13b1` **32/32**; `t4b2` **16/16**; `t4c2` **22/22**; `t7c2` **15/15**; `t12fix4f` **16/16**; **third-party matrix 51 selftests: pass=15 fail=0 unverified=36 (5 name-key + 31 fixture-missing)**; privacy scan per current wording (old 497 no longer applies; not re-run this round).
- **GateManifest** has 33 items and 10 check modules, `python3 -m tools.gate.manifest --check` → `MANIFEST-CHECK OK` rc0; declared set = executed set = CI set; the lock matches `HEAD` (an intermediate commit once changed the battery fixture without regenerating the lock, making HEAD fail its own `manifest --check` rc1; an audit caught it and it was fixed).
- **CI**: final code/CI baseline `4be15e7` (pushed to remote main, confirmed by `gh api git/ref/heads/main`; 243 commits; docs will be updated to `4be15e7` in the following doc round; final HEAD may be a docs-only `D`, normal double-anchor). ci run `52951325187` (headSha=`4be15e7`): **completed success, 6/6 jobs** (`portable` 3.10/3.11/3.12, `secrets`, `full`, `evidence`). gate-shadow run `52951325214` completed success (headSha=`4be15e7`). Prior: `2952e19` run `52948356750` failed (portability_literals; fixed by `4be15e7`: skip `@local` identities), `233441e` run `52903729445`, `e9e93e5` run `52782097212` 6/6.
- **Quality**: `quality_checks.py --assert-debt` → `files=205 grandfathered=0 hard_fail=0`, `DEBT now=0 baseline=0`, rc0; no threshold changes or `noqa` used to buy green.
- **PR contract self-test**: `python3 tools/pr_gate_checks.py --selftest` → `ALL PASS` rc0; `ci_checks` 15/15 rc0.
- **Attack-surface battery**: `python3 tests/generalization/attack_battery.py --tree . --gate` → `controls_ok=True reproduced=0 guarded=28 error=0` rc0.
- **Baseline**: `docs/TEST_BASELINE.md` is generated by `gen_baseline.py`; **`gen_baseline.py --check` was not re-run this round (unverified)**; old row values are not quoted.
- **Name hygiene**: `python3 tools/check_name_hygiene.py` fails closed rc2 without `GATE_NAME_ALIAS_KEY` (no key this round, so the with-key hit count was not re-run); aliases are HMAC entries plus a canary; wrong/missing key gives rc2. Tracked files: 504 (`git ls-files | wc -l`).
- **Shadow artifact**: `gate_result.json` carries mode/head/anchor/counts/items; `rc=2` UNVERIFIED items (external CI contexts, control-plane changes) are kept honestly, not folded into PASS; a successful shadow workflow is not a gate PASS and is reported separately.

Re-run (with `GATE_NAME_ALIAS_KEY`; without a key the name check fails closed rc2):

```bash
git clone https://github.com/ohtokaah-sys/qing-plugins.git
cd qing-plugins
git checkout 4be15e786c2f75e7cb2d41438663afe9ab6e6231
# export GATE_NAME_ALIAS_KEY in your local shell or CI secret (never in the repo)
python3 -m tools.gate.manifest --check
python3 tools/check_name_hygiene.py
python3 tools/quality_checks.py --root . --baseline tools/quality_baseline.json \
  --thresholds tools/quality_thresholds.json --assert-debt
python3 tools/gen_baseline.py --check
python3 tools/pr_gate_checks.py --selftest
python3 tests/generalization/attack_battery.py --tree . --gate
```

## 4. The audit method also needs a contract

We no longer accept "one single-session review said 0 P0/P1, so ship it". We used:

- Multiple independent sessions in parallel, each bound to **one** model; internal models can read local read-only audit material, external models receive only sanitized packs (`sanitize_accept.sh --strict` RC0; no keys/internal addresses/unredacted originals).
- Model failures, timeouts, and empty content are recorded as "no model opinion" and **do not count as pass**; model opinions are advisory and are verified locally.
- Convergence rule: **no P0/P1; ambiguous P1/P2 counts as P1; proceed only when a majority of valid models says only P2 remains**. Each finding becomes a mutation fixture before the fix; after the fix, rerun and recheck.
- The audit clone must be a **clean clone**; dangling objects/old refs in an old clone are not public history (this caused a false old-blob finding once, corrected by a clean clone).
- Privacy is handled "as clean as possible": fixing HEAD is not enough; old digests/hints/merge authors in public history are handled too. The old repo is renamed to a private archive for the audit trail; the new repo is rebuilt with clean noreply history (not "single commit"; count as printed by `git rev-list --count HEAD`).

### 4.1 Alignment with the Unified Audit Methodology v1.19 (iteration-13 pre-push baseline)

- **Evidence grades E1–E5**: E1 verbatim/greppable/recomputable, E2 image evidence, E3 unwritten claim, E4 inference, E5 retracted. Numbers here follow the E1 rule (commands and rc are re-runnable); unre-run items say "unverified"; model opinions are not facts.
- **Five gates for severity**: criterion holds, evidence grade sufficient (P0 requires E1), anchor verifiable, evidence sufficiency, no red-team objection (an objected P0 becomes "pending"). Unverified items are never written as verified.
- **Three gate commands + rc semantics**: doc gate `doc_gate` rc=71, `g4_check` rc=72, `consistency_check` rc=73 (no collision with review items 1–12 rc); doc_gate passed for the qing markdown files this round.
- **DQ-Gate G1–G6**: G1 metadata/layout, G2 terminology, G3 references, G4 projection alignment, G5 full-cell enumeration (manual), G6 merge ruling; G6 is a merge/summary (the DQ-Gate chapter), not a replacement for methodology sections 3.3 / 3.4 / 12.2 / 12.3; gate self-evidence is logged as command × config × result.
- **Code mode and staleness**: code mode uses `page=C` + `loc=path:line`, fingerprint = commit sha, stale as soon as the commit changes; hence this article pins commit `4be15e7` as the numeric anchor (docs updated to `4be15e7`; final HEAD may be docs-only `D`).
- **Iteration-13 T/P/S/C changes (all 14 P1 items of the pre-push audit closed)**: T (trust/anchor) explicit `--ci-trusted`/`GATE_CI_TRUSTED=1`, `GITHUB_ACTIONS` not trusted, full-fingerprint VALIDSIG, `anchor_provider` single anchor; P (policy) YAML-only fallback single source + `ci_entry --profile DIR` no longer misparsed as a policy name + kernel `policy_shape` compiled from the same source; S (scan surface) `kernel_shape_neutral` exemptions narrowed to token-level allowlist, docstring/dict keys fully scanned, test/selftest/fixture file exemptions kept, N0–N7 fixtures; C (contract closure) `ci_contract` expected set single-source derived + multiset closure, runner FAIL/UNVERIFIED classification, `ci.yml` full/evidence step `timeout-minutes: 35`; D (determinism) `tools/gate/timeouts.py` single constant table (`data_subject` outer 1260s = 7×120×1.5), top-level rc contract 0/1/2, process-group SIGKILL reaping; B3 fixture renamed `t13b3_yaml_only_selftest.py` and included in the full runner; B4 keyed `control_diff` adds a control-plane digest probe (policy/overlay/control-plane change → rc=2 `control-plane-change`); B7fix adds `KNOWN_LIMITS*.md` to the `is_neutral_doc` whitelist (unknown root .md files remain non-neutral).

This is not "audit until nothing is found"; it is: **within the declared scope (shadow-only), known P0/P1 are cleared, every finding has evidence and a fixture, and remaining P2s/platform residuals are accounted for, then stop.**

### 4.2 Iteration 14 (B1–B6, v1.21 pre-push audit residuals disclosed)

- **B1 (execution closure)**: aggregate selftest is in the 51-module runner (no longer escapes via ImportError); runner and `data_subject._probe` timeouts reap process groups with SIGKILL (no orphans), failures classified by real rc.
- **B2 (privacy)**: `privacy_scan` no longer excludes the path it scans (fixes "real old home-directory literal in public tree self-excluded → TOTAL 0 false green"); this round re-test TOTAL 0 / SCANNED 498 (B5fix re-test 497, the 1 diff not localized — disclosed).
- **B3 (single anchor)**: `anchor_provider` rejects self-anchor (`anchor == HEAD` returns rc=2 even on the direct call path); provider semantics match event.
- **B4 (red-green closure)**: empty items / SKIP must not be green; timeouts must not be downgraded to advisory; `ci_entry` anchor-unverified path closed (changing red-green semantics required explicit authorization).
- **B5/B5fix (docs and disclosure)**: fact ledger, key-injection matrix, trustroot policy declarations, privacy disclosure; B5fix is the docs-only terminal wording fix (4 md files, +59/-27).
- **B6 (snapshot)**: CI expected set is minimally closed from a base-side snapshot so candidates cannot self-assert; a snapshot without external anchor remains P2 (see residuals).
- **v1.21 pre-push audit result**: P0=0; of 19 P1 items, 15 closed, 2 partially closed, 2 backlog. Residuals disclosed: YAML-only `env_policy`/`attack_surface` still rc2; `--profile` is blackbox only; third-party 39/50; base snapshot has no anchor (P2); `ci_boundary` 66/66 is not in the 51 runner; `t12fix4f` concurrent sub-step has timeout flakiness.

### 4.3 Iteration 15 / residual-zero (4be15e7, 243 commits)

- **B7 TMPDIR fixed**: default `TMPDIR` gives the full `51/46/0/5` (P2-new closed; TMPDIR=/tmp no longer required).
- **B9 YAML-only fixed**: `env_policy`/`attack_surface` no longer read `gate-policy.json` directly → rc2.
- **B10 `--profile` fixed**: 10 main-chain steps consume it (`ci_checks`/`name_hygiene`/`manifest_check`/`privacy_scan`/`declarations`/`attack_surface`/`trustroot_gate`/`gate_selftests`/`portability_literals`/`meta_r3`); no `profile-unconsumed`; `generalization/attack_battery` is not a policy consumer.
- **B14/B8 closed**: base snapshot authority + base ledger `snapshot-change` approval + push `before` anchor; no-anchor only via explicit `--local-dev`; records W `fd7a1ed` / F `34509ca`.
- **B11/B13 third-party matrix**: 51 selftests: **pass=15 fail=0 unverified=36** (5 name-key + 31 fixture-missing, disclosed); `trustroot_env_policy` registers `policy_override.py`/`ci_contract.py`; `qing@local` added to policy `allowed_emails` (B11 commit identities; evidence identity fix). **Advanced to `4be15e7` (243 commits)**: fixes portability deriving `qing` from allowed_emails causing 61 hits — `check_portability_literals` skips `@local` identities; snapshot/lock regenerated; t12_5 82/82, t12fix8 15/15.
- **Counts**: tracked 508; quality 207/0; t12_5 82/82; t4b2 16/16; t4c2 22/22; t7c2 15/15; t12fix4f 16/16; t12fix6b 37/37; t12fix9 12/12; t13b1 32/32; ci_checks 15/15.
- **Still residual / not enabled**: enforcement not enabled; platform required `ci_contract` is itself candidate code (cannot self-prove), F01/F04/F06/F10 platform residuals; third-party 31 fixture-missing (unverified, disclosed).
- **v1.22 pre-push**: P1-A/P1-B/P2 and this round's residuals (B7/B9/B10/B11/B13/B14/B8) fixed/closed.

## 5. Limitations and things not proven

- **Enforcement is not enabled**; F01 same-name required-check spoofing, F04 candidate-editable required contexts, F06 solo-owner window, and F10 first-push platform behavior remain residuals. "Shadow green" does not mean "a merge is blocked by the gate". Iteration-14 residuals are in §4.2 (YAML-only env_policy/attack_surface still rc2, --profile blackbox only, third-party 39/50, base snapshot no anchor P2, ci_boundary 66 not in the 51 runner, t12fix4f concurrent timeout).
- We do not claim "any repository/any language": beyond Python plus a minimal shell adapter, JS/Go etc. return `UNVERIFIED(no-adapter-for:)`; only cells actually measured in the portability matrix are marked tested.
- The name-hygiene key lives in CI secret/local env; a public fork PR without the secret makes the check fail-closed (UNVERIFIED); such UNVERIFIED is not PASS.
- When the shadow workflow and CI start concurrently, external contexts can be UNVERIFIED due to a race; that is known shadow semantics, not folded into pass.
- Model audits are not mathematical proof; a majority can be wrong, and final judgment still rests on locally re-runnable evidence and a human decision. Every number here is tied to a final command readback; unre-run numbers are not written as verified.
- Residuals (disclosed): the legacy `tools/release_gate_policy.py` parser path and `gen_declarations`/`check_name_hygiene`/`pr_gate_checks` text-reading `release-gate.policy.yaml` directly remain; `kernel_shape_neutral` keeps the test/selftest/fixture file exemption; 5 selftests stay `UNVERIFIED(name-key)` rc=2 in a keyless environment (fail-closed). See the iteration-13 section of `KNOWN_LIMITS.md`.
- Residual P2: `yaml13` golden fallback untested; `ci_entry` full chain not re-run this round; `P1-17` alive_probe limited to the no-third-party path; shadow early-exit has an empty context.

## References

- Repository: <https://github.com/ohtokaah-sys/qing-plugins> (this article corresponds to commit `4be15e786c2f75e7cb2d41438663afe9ab6e6231`)
- The working tree is clean; historical commits once contained old home-directory literals, not rewritten, and disclosed in KNOWN_LIMITS.
- Related upstream catalog PR (public): <https://github.com/NousResearch/hermes-agent/pull/173487>
