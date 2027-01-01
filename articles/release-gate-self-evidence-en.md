# Self-Evidence and False Green in Release Gates: A Reproducible Shadow-Only Kernel Contract

> The Chinese version is the normative source: [release-gate-self-evidence-zh.md](release-gate-self-evidence-zh.md). This article states only what can be re-run from the public repository and CI readbacks; model opinions, disabled enforcement, and unmeasured generalization are not presented as conclusions.
>
> **This article corresponds to qing-plugins code baseline `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`** (short `87ee246`, A9; 322 commits over `6774267`; `git rev-list --count A9` = 329 commits; tracked 516). Final main is whatever `git ls-remote` prints now: on 2027-01-02, `HEAD` = `refs/heads/main` = `87ee246` (329 commits; if a docs-only D3 commit based on A9 lands afterwards, HEAD with docs-only = 330 commits / 323 over `6774267` — normal double-anchor: numbers and CI anchor at code baseline A9, docs HEAD recorded separately). Commit identity is no longer called "all noreply": 329 commits = 244 `ohtokaah-sys` + 83 `ohtok` (both with GitHub noreply commit email) + 2 `qing@local` (local evidence identity, declared in policy `allowed_emails`). Iteration 18 (cleanup): (1) `.gitleaks.toml` allowlist narrowed from a whole-file path exemption to two exact regexes (`t12-5-synthetic-fixture-key`, `NEVER_PRESENT_ALIAS_16S3`); gitleaks full-history scan: no leaks; (2) `docs/TEST_BASELINE.md` re-run and refreshed at A9 (`gen_baseline.py --check` RC0); (3) CI artifact byte read-back (only the gitleaks SARIF; no other gate artifact); (4) a single machine-readable source `tools/release_facts.py` + `release-facts.json` + `make release-facts-check` introduced (R18-B); (5) `.gitleaks.toml` and `release-facts.json` added to `CONTROL_EXTRA` (R18-C1; CI full failure at A8 `fb1fe5f` from the root `release-facts.json` being mixed → fixed, anchored at A9 all green); snapshot digest `1e1fef01…`. History (iterations 13–17) is in §4.1–§4.5.
>
> To re-run, check out that commit first (local clone example; after it is pushed you can also `git fetch origin <sha>`):
>
> ```bash
> git clone https://github.com/ohtokaah-sys/qing-plugins.git
> cd qing-plugins
> git checkout 87ee246e3831b3e7a6f5afbd0340e71dbd5acea5  # code baseline A9; final main HEAD is whatever git ls-remote prints (currently the same 87ee246)
> ```

## TL;DR

In December 2026 we rebuilt the release gate of a long-lived agent repository as **one kernel, one profile layer, and a set of read-only data probes**, and shipped it **shadow-only**: the gate really runs and produces an auditable artifact, but it is **not a required check and does not block merges** (enforcement is still not enabled). The failures we found were not "the model was not smart enough". They were four kinds of false green:

1. **Self-approval**: the control plane read its own criteria from the candidate tree; the candidate could edit policy, workflow, or required contexts, then approve itself.
2. **Observation distortion**: the shadow step's `exit 0` masked gate `rc=2`/crashes; a same-name required check was spoofed to `success` by a candidate push.
3. **History and privacy**: names and unsalted digests were committed to a public repository to "detect real names"; HEAD was fixed while old values remained reachable in history.
4. **Audit without stopping**: a single-session "0 P0/P1" was overturned by multi-model red-teaming; later rounds kept finding new P1s — until "cannot distinguish P1/P2" was treated as P1.

The final boundary is honest: **shadow-only code/control-plane P0/P1 are cleared and green (final code baseline `87ee246`; iteration 13 closed all 14 P1 of v1.19, iteration 14 closed 15/19 of v1.21 (2 partial/2 backlog), iteration 15 fixed v1.22 P1-A/P1-B/P2 and closed residual items (B7/B9/B10/B11/B13/B14/B8), iteration 16 fixed C1–C6/P2/CI fixes, iteration 17 fixed R17-01…R17-09 + Fix3 + Fix4, iteration 18 cleanup (gitleaks two exact regex allowlist, TEST_BASELINE re-run, CI artifact read-back, single machine-readable release-facts, CONTROL_EXTRA); clean-env runner two rounds 54/49/0/5; platform residuals disclosed (required `ci_contract` candidate code/F01/F04/F06/F10, 33 fixture-missing, `ci_boundary` 124 not in the 54 runner, historical paths not rewritten, steps lacking a completion marker recorded as unverified (P2-2), upstream PR #173487 OPEN/CHANGES_REQUESTED); enforcement not enabled**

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

All numbers below were measured (or read back from the maintainer's run) on code baseline A9 `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5` (short `87ee246`; 322 commits over `6774267`; 329 commits; tracked 516), 2027-01-02; `git ls-remote`, CI and branch-protection read-back were re-verified by the author (2027-01-02):

- **53 gate self-test modules + aggregate = runner total=54**; clean-env runner two rounds (on A5: 563.2s / 563.1s): `total=54 pass=49 fail=0 unverified=5` (`name_key=5`, `fixture_missing=0`); A9 CI full is also `54/49/0/5`. Tracked files **516** (514→516); manifest **33/10 OK** rc0; `quality_checks --assert-debt` **210/0** rc0 (with baseline RC0, without RC1); `ci_checks` **15/15** (requires a full 40-hex anchor such as `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5` or `ca46ce363a1cc27263f84cc4a8daed35880e8e26`; short SHA rejected); `t12_5` **124/124** (clean/trusted env); `t16b1` **35/35**; `t12fix4_anchor` **34/34**; `r17b3` **16/16**; `t7c2` **15/15**; `t13b1` **46/46**; `t13b3` **27/27**.
- **Third-party matrix (R17-06 single-source budget)**: default budget single source `TIMEOUT=300s`: `total=54 pass=16 fail=0 unverified=38` (5 name-key + 33 fixture-missing) rc0; SUMMARY/rc/counts consistent.
- **Privacy (R17-05)**: `TOTAL 0 / SCANNED 516 / tracked=516 / skipped=0`; verdict **unverified** (`human_names off`, rc2) — binary/`skipped>0` must not be accepted by human-only UNVERIFIED.
- **Portability literals**: scanned=380 literals=12 hits=0 rc0.
- **Attack surface (R17-04)**: rows=25 tested=25 envs=44 rc0 (`--root` fully uses the audited root: policy/HEAD/table/`git show` + two-root regression); trustroot rc0 (`scan_roots` parameterized, R17-09).
- **GateManifest** has 33 items and 10 check modules, `python3 -m tools.gate.manifest --check` → `MANIFEST-CHECK OK` rc0; declared set = executed set = CI set; the lock matches `HEAD`.
- **CI (re-verified read-back)**: run `53169104020` (headSha=`87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`): **6/6 completed success** (`portable` 3.10/3.11/3.12, `secrets`, `full`, `evidence`); gate-shadow run `53169104036` (same SHA) completed success; branch protection 6 required contexts / strict / enforce admins / reviews=1 (still not the gate's enforce). Final main is what `git ls-remote` prints now: on 2027-01-02, `HEAD`=`refs/heads/main`=`87ee246` (329 commits; with a docs-only D3 it would be 330/323, normal double-anchor).
- **Quality**: `quality_checks.py --assert-debt` → `files=210 grandfathered=0 hard_fail=0` rc0; `DEBT now=0 baseline=0`; no threshold changes or `noqa` used to buy green.
- **PR contract self-test**: `python3 tools/pr_gate_checks.py --selftest` → `ALL PASS` rc0; `ci_checks` 15/15 rc0.
- **Attack-surface battery**: `python3 tests/generalization/attack_battery.py --tree . --gate` → rc0 (row counts not quoted this round).
- **Baseline**: `docs/TEST_BASELINE.md` re-run and refreshed at A9 by `gen_baseline.py`; `python3 tools/gen_baseline.py --check` → **RC0** (`SUMMARY pass=1 fail=0 unverified=0 skip=20 of 21 checks`; legacy 9/0/0, contracts 9/0/9, pkgtests 96/0/9, cases 31/0/3 of 34; rc=0 in both envs).
- **Name hygiene**: `python3 tools/check_name_hygiene.py` fails closed rc2 without `GATE_NAME_ALIAS_KEY`; aliases are HMAC entries plus a canary; wrong/missing key gives rc2.
- **Shadow artifact**: `gate_result.json` carries mode/head/anchor/counts/items; `rc=2` UNVERIFIED items are kept honestly, not folded into PASS; a successful shadow workflow is not a gate PASS and is reported separately.
- **Old wrong numbers corrected**: the `e368b9c`/`3b96ff5` anchors and 512/53/48/107/209/37/32 are historical (iteration 16 and earlier); iteration-17 figures 514/54/49/124/210/38/33 → current 516/54/49/124/210/38/33.
- **gitleaks (R18-A)**: `.gitleaks.toml` allowlist = two exact regexes: `t12-5-synthetic-fixture-key`, `NEVER_PRESENT_ALIAS_16S3` (no longer a whole-file path exemption); `gitleaks git` full history → **no leaks**; CI `secrets` uploads `gitleaks-results.sarif` (run `53153894381`), artifact byte read-back: zip 6780B (digest `sha256:e04131b8…`) → `results.sarif` 45825B, sha256 `f1cc1fc5bf34d5e9643655ac6480ff4681e27aa9c2c639f03067fc7ea8595e3d`; no other gate artifact.
- **Single machine-readable source (R18-B)**: `tools/release_facts.py` + `release-facts.json` + `make release-facts-check` (`--check` RC0, measured on the A9 tree 2027-01-02); `release-facts.json`: tracked 516, selftest_modules 53, runner_total 54, manifest_items 33, quality 210/0, snapshot_digest `1e1fef01…`, schema `release-facts-1`; `.gitleaks.toml` and `release-facts.json` are both in `CONTROL_EXTRA` (R18-C1).

Re-run (with `GATE_NAME_ALIAS_KEY`; without a key the name check fails closed rc2):

```bash
git clone https://github.com/ohtokaah-sys/qing-plugins.git
cd qing-plugins
git checkout 87ee246e3831b3e7a6f5afbd0340e71dbd5acea5  # code baseline A9; final main HEAD is whatever git ls-remote prints
# export GATE_NAME_ALIAS_KEY in your local shell or CI secret (never in the repo)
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

## 4. The audit method also needs a contract

We no longer accept "one single-session review said 0 P0/P1, so ship it". We used:

- Multiple independent sessions in parallel, each bound to **one** model; internal models can read local read-only audit material, external models receive only sanitized packs (`sanitize_accept.sh --strict` RC0; no keys/internal addresses/unredacted originals).
- Model failures, timeouts, and empty content are recorded as "no model opinion" and **do not count as pass**; model opinions are advisory and are verified locally.
- Convergence rule: **no P0/P1; ambiguous P1/P2 counts as P1; proceed only when a majority of valid models says only P2 remains**. Each finding becomes a mutation fixture before the fix; after the fix, rerun and recheck.
- The audit clone must be a **clean clone**; dangling objects/old refs in an old clone are not public history (this caused a false old-blob finding once, corrected by a clean clone).
- Privacy is handled "as clean as possible": fixing HEAD is not enough; old digests/hints/merge authors in public history are handled too. The old repo is renamed to a private archive for the audit trail; after the new repo was rebuilt, commit identities are counted honestly (baseline A9 `87ee246` has 329 commits: 244 `ohtokaah-sys` + 83 `ohtok`, both with GitHub noreply commit email, + 2 `qing@local` (local evidence identity, declared in policy `allowed_emails`); no longer described as "all noreply"; count as printed by `git rev-list --count HEAD`).

### 4.1 Alignment with the Unified Audit Methodology v1.19 (iteration-13 pre-push baseline)

- **Evidence grades E1–E5**: E1 verbatim/greppable/recomputable, E2 image evidence, E3 unwritten claim, E4 inference, E5 retracted. Numbers here follow the E1 rule (commands and rc are re-runnable); unre-run items say "unverified"; model opinions are not facts.
- **Five gates for severity**: criterion holds, evidence grade sufficient (P0 requires E1), anchor verifiable, evidence sufficiency, no red-team objection (an objected P0 becomes "pending"). Unverified items are never written as verified.
- **Three gate commands + rc semantics**: doc gate `doc_gate` rc=71, `g4_check` rc=72, `consistency_check` rc=73 (no collision with review items 1–12 rc); doc_gate passed for the qing markdown files this round.
- **DQ-Gate G1–G6**: G1 metadata/layout, G2 terminology, G3 references, G4 projection alignment, G5 full-cell enumeration (manual), G6 merge ruling; G6 is a merge/summary (the DQ-Gate chapter), not a replacement for methodology sections 3.3 / 3.4 / 12.2 / 12.3; gate self-evidence is logged as command × config × result.
- **Code mode and staleness**: code mode uses `page=C` + `loc=path:line`, fingerprint = commit sha, stale as soon as the commit changes; hence this article pins code baseline A9 `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5` (short `87ee246`) as the numeric anchor; final main HEAD is whatever `git ls-remote` prints now (the same `87ee246` on 2027-01-02; a docs-only D3 commit on top of A9 would be the normal double-anchor).
- **Iteration-13 T/P/S/C changes (all 14 P1 items of the pre-push audit closed)**: T (trust/anchor) explicit `--ci-trusted`/`GATE_CI_TRUSTED=1`, `GITHUB_ACTIONS` not trusted, full-fingerprint VALIDSIG, `anchor_provider` single anchor; P (policy) YAML-only fallback single source + `ci_entry --profile DIR` no longer misparsed as a policy name + kernel `policy_shape` compiled from the same source; S (scan surface) `kernel_shape_neutral` exemptions narrowed to token-level allowlist, docstring/dict keys fully scanned, test/selftest/fixture file exemptions kept, N0–N7 fixtures; C (contract closure) `ci_contract` expected set single-source derived + multiset closure, runner FAIL/UNVERIFIED classification, `ci.yml` full/evidence step `timeout-minutes: 35`; D (determinism) `tools/gate/timeouts.py` single constant table (`data_subject` outer 1260s = 7×120×1.5), top-level rc contract 0/1/2, process-group SIGKILL reaping; B3 fixture renamed `t13b3_yaml_only_selftest.py` and included in the full runner; B4 keyed `control_diff` adds a control-plane digest probe (policy/overlay/control-plane change → rc=2 `control-plane-change`); B7fix adds `KNOWN_LIMITS*.md` to the `is_neutral_doc` whitelist (unknown root .md files remain non-neutral).

This is not "audit until nothing is found"; it is: **within the declared scope (shadow-only), known P0/P1 are cleared, every finding has evidence and a fixture, and remaining P2s/platform residuals are accounted for, then stop.**

### 4.2 Iteration 14 (B1–B6, v1.21 pre-push audit residuals disclosed)

- **B1 (execution closure)**: aggregate selftest is in the 51-module runner (no longer escapes via ImportError); runner and `data_subject._probe` timeouts reap process groups with SIGKILL (no orphans), failures classified by real rc.
- **B2 (privacy)**: `privacy_scan` no longer excludes the path it scans (fixes "real old home-directory literal in public tree self-excluded → TOTAL 0 false green"); iteration-16 re-test: TOTAL 0 / SCANNED **512** / tracked=512 / skipped=0, verdict unverified (`human_names=off`, rc2); the old 498/497 wording is superseded.
- **B3 (single anchor)**: `anchor_provider` rejects self-anchor (`anchor == HEAD` returns rc=2 even on the direct call path); provider semantics match event.
- **B4 (red-green closure)**: empty items / SKIP must not be green; timeouts must not be downgraded to advisory; `ci_entry` anchor-unverified path closed (changing red-green semantics required explicit authorization).
- **B5/B5fix (docs and disclosure)**: fact ledger, key-injection matrix, trustroot policy declarations, privacy disclosure; B5fix is the docs-only terminal wording fix (4 md files, +59/-27).
- **B6 (snapshot)**: CI expected set is minimally closed from a base-side snapshot so candidates cannot self-assert; a snapshot without external anchor remains P2 (see residuals).
- **v1.21 pre-push audit result**: P0=0; of 19 P1 items, 15 closed, 2 partially closed, 2 backlog. Residuals disclosed: YAML-only `env_policy`/`attack_surface` still rc2; `--profile` is blackbox only; third-party 39/50; base snapshot has no anchor (P2); `ci_boundary` 66/66 is not in the 51 runner; `t12fix4f` concurrent sub-step has timeout flakiness.

### 4.3 Iteration 15 / residual-zero (4be15e7, 243 commits) — history section (iteration-15 numbers; see §4.4 for final wording)

- **B7 TMPDIR fixed**: default `TMPDIR` gives the full `51/46/0/5` (P2-new closed; TMPDIR=/tmp no longer required).
- **B9 YAML-only fixed**: `env_policy`/`attack_surface` no longer read `gate-policy.json` directly → rc2.
- **B10 `--profile` fixed**: 10 main-chain steps consume it (`ci_checks`/`name_hygiene`/`manifest_check`/`privacy_scan`/`declarations`/`attack_surface`/`trustroot_gate`/`gate_selftests`/`portability_literals`/`meta_r3`); no `profile-unconsumed`; `generalization/attack_battery` is not a policy consumer.
- **B14/B8 closed**: base snapshot authority + base ledger `snapshot-change` approval + push `before` anchor; no-anchor only via explicit `--local-dev`; records W `fd7a1ed` / F `34509ca`.
- **B11/B13 third-party matrix**: 51 selftests: **pass=15 fail=0 unverified=36** (5 name-key + 31 fixture-missing, disclosed); `trustroot_env_policy` registers `policy_override.py`/`ci_contract.py`; `qing@local` added to policy `allowed_emails` (B11 commit identities; evidence identity fix). **Advanced to `4be15e7` (243 commits)**: fixes portability deriving `qing` from allowed_emails causing 61 hits — `check_portability_literals` skips `@local` identities; snapshot/lock regenerated; t12_5 82/82, t12fix8 15/15.
- **Counts**: tracked 508; quality 207/0; t12_5 82/82; t4b2 16/16; t4c2 22/22; t7c2 15/15; t12fix4f 16/16; t12fix6b 37/37; t12fix9 12/12; t13b1 32/32; ci_checks 15/15.
- **Still residual / not enabled**: enforcement not enabled; platform required `ci_contract` is itself candidate code (cannot self-prove), F01/F04/F06/F10 platform residuals; third-party 31 fixture-missing (unverified, disclosed).
- **v1.22 pre-push**: P1-A/P1-B/P2 and this round's residuals (B7/B9/B10/B11/B13/B14/B8) fixed/closed.

### 4.4 Iteration 16 (e368b9c, 281 commits; C1–C6 + P2 + CI fixes) — history section (iteration-16 numbers; see §4.6 for final wording)

- **C1 snapshot binding**: `snapshot-change` must bind `target_digest` exactly (iteration-16 snapshot digest `ca2dc789…`, W `4e3b6fd`); the iteration-15 digest-less snapshot record is invalid; base anchor must be 40-hex, not HEAD, strict ancestor.
- **C2 empty shells and classification**: manifest discovery catches `BaseException`/`SystemExit` empty shells fail-closed; runner emits structured unverified (`fixture-missing` must not be swallowed by `name-key`); `ci_entry` outer step-level timeout + process-group reaping.
- **C3 scan surface**: privacy scans all tracked files (no extension whitelist; `setup.cfg` etc. included; undecodable/binary explicitly SKIPPED; dimension unverified enters top-level verdict); portability exact `@local` token.
- **C4 root context**: `data_subject`/`attack_surface` anchor context uses the audited root.
- **C5 profile end to end**: `--profile` end to end (`t13b3` 27/27).
- **C6 third-party matrix scripted**: `make third-party-matrix` / `tools/gen_third_party_matrix.py` rc0: total=53 pass=16 fail=0 unverified=37 (5 name-key + 32 fixture-missing).
- **P2**: `CONTROL_EXTRA` adds `KNOWN_LIMITS.en.md`; blackbox no-key→unverified; `--local-dev` CLI; `GATE_ALLOW` ledger trail; evidence budget derivation; `--only` empty set rc2; regenerate wording.
- **CI fixes**: `.gitleaks.toml` path-allowlists only the `t16s3` synthetic fixture (assembled at runtime); `t12fix4_anchor` commit-tree fixes fixture identity; evidence `_ci_unverified_marker` parses per-step sections and accepts only structured reasons.
- **Identity wording corrected**: baseline `e368b9c` has 288 commits: 203 `ohtokaah-sys` (GitHub noreply commit email) + 83 `ohtok` (GitHub noreply commit email) + 2 `qing@local` (local evidence identity, declared in policy `allowed_emails`) (policy `allowed_emails` declares it); no longer "all noreply".
- **Docs corrections**: SCANNED 512, quality 209/0, 205/207 removed, private handoff paths removed, `DSH_kaah`→`<workspace>`, old home-directory/history paths not rewritten and disclosed, B8 new wording.
- **Residuals (disclosed)**: required `ci_contract` candidate code (F01/F04/F06/F10); enforcement not enabled / shadow-only; 32 fixture-missing; `ci_boundary` 107 not in the 53 runner; history contains `/home/<user>/<workspace>/...` and `/tmp/r15b11b/acme_tp` (not rewritten).

### 4.5 Iteration 17 (A7 85322a5, 321 commits; R17-01…R17-09 + Fix3 + Fix4) — history section (iteration-17 numbers; see §4.6 for final wording)

- **R17-01 v1→v2 compatibility snapshot binding**: v1→v2 compatibility also requires an exact base-ledger `target_digest`; W `4a1cece` R17-snapshot digest `d13a454e…`, W2 `ca46ce3` R17-snapshot-fix3 digest `1e1fef01…`; anchor A6 `0a9346d` / A7 `85322a5`.
- **R17-02 `os._exit(0)`/zero-output fail-closed**: registry discovery in an isolated subprocess; completion markers on all 19 plain authoritative steps (rc=0 without marker → unverified).
- **R17-03 trusted CI path**: disables `GATE_ALLOW_NO_BASE_SNAPSHOT` and `--local-dev` (`ci_contract` inner layer + `ci_entry` filters `GATE_ALLOW`).
- **R17-04 `attack_surface --root`**: policy/HEAD/table/`git show` all use the audited root + two-root regression.
- **R17-05 privacy**: binary/`skipped>0` must not be accepted by human-only UNVERIFIED.
- **R17-06 matrix budget**: default budget single source 300s (`TIMEOUT`) + SUMMARY/rc/count consistency.
- **R17-07 profile guards**: derived from consumer declarations (`gate_selftests` moved out).
- **R17-08 docs facts**: CI green / `--assert-debt` with baseline RC0, without RC1 / `GITHUB_ACTIONS` wording / fresh-clone prerequisite / counts.
- **R17-09 trustroot**: `scan_roots` parameterized.
- **Fix3**: `t12_5` test entry isolates ambient `GATE_CI_TRUSTED`. **Fix4**: completion markers on all plain authoritative steps.
- **Counts**: tracked 514; runner total=54 (53 selftests + aggregate); `54/49/0/5`; `t12_5` 124/124; `t16b1` 35/35; `t12fix4_anchor` 34/34; `r17b3` 16/16; `t7c2` 15/15; `t13b1` 46/46; `t13b3` 27/27; quality 210/0 rc0; manifest 33/10 OK; `ci_checks` 15/15; privacy TOTAL 0 / SCANNED 514 / tracked=514 / skipped=0 (verdict unverified, rc2); portability 379/12/0; attack_surface 25/25 envs 44; trustroot rc0; third-party matrix 54/16/0/38 rc0 (5 name-key + 33 fixture-missing).
- **CI (re-verified)**: run `53148201030` (headSha A7) 6/6 completed success; shadow `53148200981` success; protection 6 contexts / strict / enforce / reviews=1.
- **Residuals (disclosed)**: required `ci_contract` candidate code F01/F04/F06/F10; enforcement not enabled / shadow-only; 33 fixture-missing; `ci_boundary` 124 not in the 54 runner; history `/home/<user>/<workspace>/...` and `/tmp/r15b11b/acme_tp` not rewritten.
- **Old wrong numbers corrected**: iteration-17 figures 514/54/49/124/210/38/33 → current 516/54/49/124/210/38/33 (iteration-17 numbers kept as history).

### 4.6 Iteration 18 (A9 87ee246, 329 commits; cleanup)

- **R18-A gitleaks allowlist narrowed**: `.gitleaks.toml` changed from a whole-file path exemption to two exact regexes (`t12-5-synthetic-fixture-key`, `NEVER_PRESENT_ALIAS_16S3`); `gitleaks git` full-history scan → no leaks. The CI `secrets` job uploads `gitleaks-results.sarif` (run `53153894381`); artifact byte read-back: zip 6780B (digest `sha256:e04131b8…`) → unpacked `results.sarif` 45825B, sha256 `f1cc1fc5bf34d5e9643655ac6480ff4681e27aa9c2c639f03067fc7ea8595e3d`; this is the only SARIF artifact, no other gate artifact.
- **R18-A TEST_BASELINE re-run**: `docs/TEST_BASELINE.md` re-run and refreshed at A9; `python3 tools/gen_baseline.py --check` → RC0 (`SUMMARY pass=1 fail=0 unverified=0 skip=20 of 21 checks`; legacy 9/0/0, contracts 9/0/9, pkgtests 96/0/9, cases 31/0/3 of 34; rc=0 in both envs).
- **R18-B single machine-readable source**: `tools/release_facts.py` + `release-facts.json` + `make release-facts-check` introduced; `python3 tools/release_facts.py --check` → RC0 (A9 tree, 2027-01-02); `release-facts.json` records tracked 516, selftest_modules 53, runner_total 54, manifest_items 33, quality 210/0, snapshot_digest `1e1fef01…`, schema `release-facts-1`.
- **R18-C1 CONTROL_EXTRA**: `.gitleaks.toml` and `release-facts.json` added to `CONTROL_EXTRA` (root files enter context); CI full at A8 `fb1fe5f` (319/326) failed because the root `release-facts.json` was mixed → fixed, anchored at A9 `87ee246` (322/329).
- **Counts (A9 measured / maintainer read-back, 2027-01-02)**: tracked **516** (514→516); runner total=54 (53 selftests + aggregate) `54/49/0/5`; `t12_5` 124/124; `t16b1` 35/35; `t12fix4_anchor` 34/34; `r17b3` 16/16; `t7c2` 15/15; `t13b1` 46/46; `t13b3` 27/27; quality 210/0 rc0; manifest 33/10 OK; `ci_checks` 15/15; privacy `TOTAL 0 / SCANNED 516 / tracked=516 / skipped=0` (verdict unverified, rc2); portability 380/12/0 rc0; third-party matrix `54/16/0/38` rc0 (33 fixture-missing + 5 name-key); snapshot digest `1e1fef01…`.
- **CI (re-verified read-back, 2027-01-02)**: run `53169104020` (headSha=`87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`) **6/6 completed success** (`portable` 3.10/3.11/3.12, `secrets`, `full`, `evidence`); gate-shadow run `53169104036` (same SHA) completed success; branch protection 6 required contexts / strict / enforce admins / reviews=1 (still not the gate's enforce). `git ls-remote` now: `HEAD`=`refs/heads/main`=`87ee246e…` (329 commits); with docs-only D3 it would be 330 commits / 323 over `6774267` (normal double-anchor).
- **Residuals (disclosed)**: platform F01/F04/F06/F10; enforcement not enabled / shadow-only; 33 fixture-missing; `ci_boundary` 124 not in the 54 runner; historical paths `/home/<user>/<workspace>/...` and `/tmp/r15b11b/acme_tp` not rewritten; steps lacking a completion marker recorded as `unverified` (not `pass`) (P2-2); upstream PR #173487 OPEN/CHANGES_REQUESTED.
- **Old numbers corrected**: iteration-17 wording 514/54/49/124/210/38/33 → current 516/54/49/124/210/38/33; `514` stays only as iteration-17 history.


## 5. Limitations and things not proven

- **Enforcement is not enabled**; F01 same-name required-check spoofing, F04 candidate-editable required contexts, F06 solo-owner window, and F10 first-push platform behavior remain residuals. "Shadow green" does not mean "a merge is blocked by the gate". Iteration-18 residuals are in §4.6 (required `ci_contract` candidate code, 33 fixture-missing, `ci_boundary` 124 not in the 54 runner, history contains `/home/<user>/<workspace>/...` and `/tmp/r15b11b/acme_tp` (not rewritten), steps lacking a completion marker recorded as unverified (P2-2), upstream PR #173487 OPEN/CHANGES_REQUESTED).
- We do not claim "any repository/any language": beyond Python plus a minimal shell adapter, JS/Go etc. return `UNVERIFIED(no-adapter-for:)`; only cells actually measured in the portability matrix are marked tested.
- The name-hygiene key lives in CI secret/local env; a public fork PR without the secret makes the check fail-closed (UNVERIFIED); such UNVERIFIED is not PASS.
- When the shadow workflow and CI start concurrently, external contexts can be UNVERIFIED due to a race; that is known shadow semantics, not folded into pass.
- Model audits are not mathematical proof; a majority can be wrong, and final judgment still rests on locally re-runnable evidence and a human decision. Every number here is tied to a final command readback; unre-run numbers are not written as verified.
- Residuals (disclosed): the legacy `tools/release_gate_policy.py` parser path and `gen_declarations`/`check_name_hygiene`/`pr_gate_checks` text-reading `release-gate.policy.yaml` directly remain; `kernel_shape_neutral` keeps the test/selftest/fixture file exemption; 5 selftests stay `UNVERIFIED(name-key)` rc=2 in a keyless environment (fail-closed). See the iteration-13 section of `KNOWN_LIMITS.md`.
- Residual P2: `yaml13` golden fallback untested; `ci_entry` full chain not re-run this round; `P1-17` alive_probe limited to the no-third-party path; shadow early-exit has an empty context.

## References

- Repository: <https://github.com/ohtokaah-sys/qing-plugins> (this article corresponds to code baseline commit `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5` (A9); final main HEAD is whatever `git ls-remote` prints now, `87ee246` on 2027-01-02)
- The working tree is clean; historical commits once contained old home-directory literals, not rewritten, and disclosed in KNOWN_LIMITS.
- Related upstream catalog PR (public): <https://github.com/NousResearch/hermes-agent/pull/173487>