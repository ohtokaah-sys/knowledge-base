# Self-Evidence and False Green in Release Gates: A Reproducible Shadow-Only Kernel Contract

> The Chinese version is the normative source: [release-gate-self-evidence-zh.md](release-gate-self-evidence-zh.md). This article states only what can be re-run from the public repository and CI readbacks; model opinions, disabled enforcement, and unmeasured generalization are not presented as conclusions.
>
> **This article corresponds to qing-plugins commit `9f10b1b21eddc735f575bf5ff54c52d54244908c`** (short `9f10b1b`; pushed to remote main — `git ls-remote origin main` read back this SHA on 2026-12-30; 66 commits relative to `6774267`: code baseline `e3edb78` = iteration 12 T12-9+T12-10, T12-7 doc commit `5a0e1b0`, T12-11 = push-event bootstrap fix making gate.yml checkout `event.after`, T12-12 = t4c1/t4dfix2 static-audit sync to the T12-11 push rule; full runner 47/42/0/5 in 369.7s per maintainer readback).
>
> To re-run, check out that commit first (local clone example; after it is pushed you can also `git fetch origin <sha>`):
>
> ```bash
> git clone https://github.com/ohtokaah-sys/qing-plugins.git
> cd qing-plugins
> git checkout 9f10b1b21eddc735f575bf5ff54c52d54244908c
> ```

## TL;DR

In December 2026 we rebuilt the release gate of a long-lived agent repository as **one kernel, one profile layer, and a set of read-only data probes**, and shipped it **shadow-only**: the gate really runs and produces an auditable artifact, but it is **not a required check and does not block merges** (enforcement is not enabled). The failures we found were not "the model was not smart enough". They were four kinds of false green:

1. **Self-approval**: the control plane read its own criteria from the candidate tree; the candidate could edit policy, workflow, or required contexts, then approve itself.
2. **Observation distortion**: the shadow step's `exit 0` masked gate `rc=2`/crashes; a same-name required check was spoofed to `success` by a candidate push.
3. **History and privacy**: names and unsalted digests were committed to a public repository to "detect real names"; HEAD was fixed while old values remained reachable in history.
4. **Audit without stopping**: a single-session "0 P0/P1" was overturned by multi-model red-teaming; later rounds kept finding new P1s — until "cannot distinguish P1/P2" was treated as P1.

The final boundary is honest: **code/control-plane P0/P1 for shadow-only are cleared and green (code baseline `e3edb78`); enforcement is not enabled**. Same-name required-check spoofing (F01), candidate-editable required contexts (F04), the solo-owner protection window (F06), and first-push platform behavior (F10) remain platform residuals; we do not claim the gate is enforced.

## 1. Goal and hard boundaries

The gate must answer one question: **relative to an anchor the candidate cannot tamper with, does this commit satisfy the declared contract?** So the first design principle is not "check more", but:

- The anchor comes from server-side facts on a protected ref: `pull_request.base.sha` for PRs, `event.before` for pushes, the previous stable tag for releases; `anchor == HEAD` is rejected and strict ancestry is required.
- The control plane (policy/profile/runner/checks) is read from the anchor only; the candidate head is **read-only data**: `--subject <readonly data dir>`, base tools execute, the subject never enters `sys.path`, and candidate code is not executed.
- One verdict: `max_severity` / exit codes `0/1/2/3`; missing inputs, unknown keys, empty scope, and missing adapters are fail-closed. "Not checked" is never PASS.
- The contract is declared: `gate-manifest` (33 items, 10 check modules) plus automatic registry/lock; CI matrix, profile checks, external evidence, and advisories are separated; **only `required.checks` block**, advisories do not impersonate blocking.
- A waiver may only be read through base `GATE_ANCHOR_SHA` or `--local-dev + HEAD~1`; the owner must be in `governance.owners`; missing base, old ancestor, self-written, or unrelated targets are rejected.
- Shadow is not a second gate: `--shadow` is a switch on the same kernel (`--mode pr|push-main --shadow` adds a `shadow` block to the artifact; `--mode shadow` is a local report-only mode with a self-anchored single run and no appended context item); it is not required and does not block. Enforcement needs a separate platform decision.

## 2. False greens we actually caught

| Failure mode | Symptom | Disposal |
|---|---|---|
| Candidate self-approval | Same-PR policy/workflow edits weaken the gate's own criteria | Control plane/anchor read from base; candidate is read-only data |
| New-file escape | Files present only in the candidate head bypassed the judge view | `_prune_to_tracked` uses the candidate head's tracked list; `materialize(head_sha)` |
| Empty result still green | Under `set +e ... exit 0`, a python crash/empty artifact is still success | Validate `/tmp/gate_result.json` is non-empty, parseable, `rc∈{0,1,2}` and equals process rc; missing/corrupt exits 1; artifact `if-no-files-found: error` |
| Probe scanned wrong tree | The name-hygiene probe used control `ROOT` and scanned base, not candidate head | Probe gets the judge root explicitly; base code, candidate data |
| Required missing key job | Name hygiene ran only in full/evidence, while required listed only portable/secrets | Protection expanded to six required contexts: portable 3.10/3.11/3.12, secrets, full, evidence (still not gate enforcement) |
| Secret too broad | CI secret at workflow/job level was readable by third-party actions | Inject only into `make ci` / `make evidence` steps; shadow whitelists the key only where gate.yml itself needs it |
| Real names in public repo | Alias/deployment literals were plaintext in profile; old history was public | Remove plaintext aliases/examples; only hash/HMAC aliases; **old repo archived private, new repo rebuilt with clean history** |
| Unsalted digests | `sha256(name)` for 2-character names is brute-forceable | Keyed `hmac-sha256:<len>:<hex>`; key only in CI secret/local env; **canary** means no key/wrong key/rotated key all produce rc=2, never silent 0 hits |
| Reversed docs | Docs still said "codepoints / old history exception / no key needed" | Docs updated with implementation (iteration 12 T12-7 doc round re-synced counts and command paths); residual dead references/P2s are recorded, not called clean |

Four platform issues **cannot be fixed by code**: a same-name required check can be spoofed by a candidate push (F01); required contexts come from candidate-editable `ci.yml` (F04); a solo owner with no second reviewer needs a temporary protection window (F06); and first-push platform behavior (F10). Our answer is therefore: **do not enable enforcement**; publish the shadow artifact and evidence, and let platform mechanisms decide.

## 3. Reproducible contract and evidence

All numbers below were measured (or read back from the maintainer's run) on code baseline `e3edb78` (the doc commit `5a0e1b0` changes markdown only, no code; the two T12-11 commits on top only touch the workflow bootstrap — push event checks out `event.after`, PR still uses `base.sha`), 2026-12-30:

- **47 gate self-test modules** (`ls tools/gate/*_selftest.py | wc -l` = 47); full runner: the maintainer's verify4 run on `e3edb78` printed `total=47 pass=42 fail=0 unverified=5` (360.3s, key=unset); the 5 UNVERIFIED are name-hygiene HMAC-key related (expected, not failures). Iteration 12 T12-9 once introduced 8 failures; T12-10 fixed them and merged into main.
- **GateManifest** has 33 items and 10 check modules, `python3 -m tools.gate.manifest --check` → `MANIFEST-CHECK OK` rc0; declared set = executed set = CI set; the lock matches `HEAD` (an intermediate commit once changed the battery fixture without regenerating the lock, making HEAD fail its own `manifest --check` rc1; an audit caught it and it was fixed).
- **CI**: for the final HEAD `9f10b1b` (pushed to remote main, confirmed by `git ls-remote origin main` on 2026-12-30), CI has been read back (maintainer's GitHub Actions readback, 2026-12-30): ci run `52583916411` 6/6 jobs success (`portable` 3.10/3.11/3.12, `secrets`, `full`, `evidence`); gate-shadow run `52583916581` success (gate-keyed + gate-shadow passed); artifacts: `gate-shadow-result` `2005` B, `gitleaks-results.sarif` `6780` B (basis = byte sizes from the Actions artifact list readback, provided by the maintainer; this article did not query Actions independently). Earlier remote main `6774267` had the same 6 contexts green.
- **Quality**: `quality_checks.py --assert-debt` → `files=199 grandfathered=0 hard_fail=0`, `DEBT now=0 baseline=0`, rc0; no threshold changes or `noqa` used to buy green.
- **PR contract self-test**: `python3 tools/pr_gate_checks.py --selftest` → `ALL PASS` rc0.
- **Attack-surface battery**: `python3 tests/generalization/attack_battery.py --tree . --gate` → `controls_ok=True reproduced=0 guarded=28 error=0` rc0.
- **Baseline**: `docs/TEST_BASELINE.md` is generated by `gen_baseline.py`; **`gen_baseline.py --check` was not re-run this round (unverified)**; old row values are not quoted.
- **Name hygiene**: `python3 tools/check_name_hygiene.py` fails closed rc2 without `GATE_NAME_ALIAS_KEY` (no key this round, so the with-key hit count was not re-run); aliases are HMAC entries plus a canary; wrong/missing key gives rc2. Tracked files: 498 (`git ls-files | wc -l`).
- **Shadow artifact**: `gate_result.json` carries mode/head/anchor/counts/items; `rc=2` UNVERIFIED items (external CI contexts, control-plane changes) are kept honestly, not folded into PASS; a successful shadow workflow is not a gate PASS and is reported separately.

Re-run (with `GATE_NAME_ALIAS_KEY`; without a key the name check fails closed rc2):

```bash
git clone https://github.com/ohtokaah-sys/qing-plugins.git
cd qing-plugins
git checkout 9f10b1b21eddc735f575bf5ff54c52d54244908c
export GATE_NAME_ALIAS_KEY=...   # local/CI secret only; never in the repo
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

### 4.1 Alignment with the Unified Audit Methodology v1.18 (baseline pack v1.0.3)

- **Evidence grades E1–E5**: E1 verbatim/greppable/recomputable, E2 image evidence, E3 unwritten claim, E4 inference, E5 retracted. Numbers here follow the E1 rule (commands and rc are re-runnable); unverified items say "unverified"; model opinions are not facts.
- **Five gates for severity**: criterion holds, evidence grade sufficient (P0 requires E1), anchor verifiable, evidence sufficiency, no red-team objection (an objected P0 becomes "pending"). Unverified items are never written as verified.
- **Three gate commands + rc semantics**: doc gate `doc_gate` rc=71, `g4_check` rc=72, `consistency_check` rc=73 (no collision with review items 1–12 rc); the five qing markdown files returned doc_gate rc 0.
- **DQ-Gate G1–G6**: G1 metadata/layout, G2 terminology, G3 references, G4 projection alignment, G5 full-cell enumeration (manual), G6 merge ruling; G6 is a merge/summary (the DQ-Gate chapter), not a replacement for methodology sections 3.3 / 3.4 / 12.2 / 12.3; gate self-evidence is logged as command × config × result.
- **Code mode and staleness**: code mode uses `page=C` + `loc=path:line`, fingerprint = commit sha, stale as soon as the commit changes; hence this article pins commit `9f10b1b` as the numeric anchor.

This is not "audit until nothing is found"; it is: **within the declared scope (shadow-only), known P0/P1 are cleared, every finding has evidence and a fixture, and remaining P2s/platform residuals are accounted for, then stop.**

## 5. Limitations and things not proven

- **Enforcement is not enabled**; F01 same-name required-check spoofing, F04 candidate-editable required contexts, F06 solo-owner window, and F10 first-push platform behavior remain residuals. "Shadow green" does not mean "a merge is blocked by the gate".
- We do not claim "any repository/any language": beyond Python plus a minimal shell adapter, JS/Go etc. return `UNVERIFIED(no-adapter-for:)`; only cells actually measured in the portability matrix are marked tested.
- The name-hygiene key lives in CI secret/local env; a public fork PR without the secret makes the check fail-closed (UNVERIFIED); such UNVERIFIED is not PASS.
- When the shadow workflow and CI start concurrently, external contexts can be UNVERIFIED due to a race; that is known shadow semantics, not folded into pass.
- Model audits are not mathematical proof; a majority can be wrong, and final judgment still rests on locally re-runnable evidence and a human decision. Every number here is tied to a final command readback; unverified numbers are not written as verified.
- Residual P1-09: compiled policy now compiles `gate-policy.json` (single entry), but the `kernel_shape_neutral` policy-shape sub-check still looks for `gate-policy.json` first (UNVERIFIED on stranger repos with yaml only); legacy CLI and some yaml-text consumers plus the three-file exclusion are listed in the iteration-12 section of `KNOWN_LIMITS.md`.
- Residual P2: `yaml13` golden fallback untested; `ci_entry` full chain not re-run this round; `P1-17` alive_probe limited to the no-third-party path; shadow early-exit has an empty context.

## References

- Repository: <https://github.com/ohtokaah-sys/qing-plugins> (this article corresponds to commit `9f10b1b21eddc735f575bf5ff54c52d54244908c`)
- The old history exists only as a private archive for audit traceability and is not publicly accessible; the public repo keeps only clean history.
- Related upstream catalog PR (public): <https://github.com/NousResearch/hermes-agent/pull/173487>
