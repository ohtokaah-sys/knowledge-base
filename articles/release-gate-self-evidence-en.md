# Self-Evidence and False Green in Release Gates: A Reproducible Shadow-Only Kernel Contract

> The Chinese version is the normative source: [release-gate-self-evidence-zh.md](release-gate-self-evidence-zh.md). This article states only what can be re-run from the public repository and CI readbacks; model opinions, disabled enforcement, and unmeasured generalization are not presented as conclusions.

## TL;DR

In December 2026 we rebuilt the release gate of a long-lived agent repository as **one kernel, one profile layer, and a set of read-only data probes**, and shipped it **shadow-only**: the gate really runs and produces an auditable artifact, but it is **not a required check and does not block merges**. The failures we found were not "the model was not smart enough". They were four kinds of false green:

1. **Self-approval**: the control plane read its own criteria from the candidate tree; the candidate could edit policy, workflow, or required contexts, then approve itself.
2. **Observation distortion**: the shadow step's `exit 0` masked gate `rc=2`/crashes; a same-name required check was spoofed to `success` by a candidate push.
3. **History and privacy**: names and unsalted digests were committed to a public repository to "detect real names"; HEAD was fixed while old values remained reachable in history.
4. **Audit without stopping**: a single-session "0 P0/P1" was overturned by multi-model red-teaming; later rounds kept finding new P1s — until "cannot distinguish P1/P2" was treated as P1.

The final boundary is honest: **code/control-plane P0/P1 for shadow-only are cleared and green; enforcement is not enabled**. Same-name required-check spoofing, candidate-editable required contexts, and the solo-owner protection window remain platform residuals; we do not claim the gate is enforced.

## 1. Goal and hard boundaries

The gate must answer one question: **relative to an anchor the candidate cannot tamper with, does this commit satisfy the declared contract?** So the first design principle is not "check more", but:

- The anchor comes from server-side facts on a protected ref: `pull_request.base.sha` for PRs, `event.before` for pushes, the previous stable tag for releases; `anchor == HEAD` is rejected and strict ancestry is required.
- The control plane (policy/profile/runner/checks) is read from the anchor only; the candidate head is **read-only data**: `--subject <readonly data dir>`, base tools execute, the subject never enters `sys.path`, and candidate code is not executed.
- One verdict: `max_severity` / exit codes `0/1/2/3`; missing inputs, unknown keys, empty scope, and missing adapters are fail-closed. "Not checked" is never PASS.
- The contract is declared: `gate-manifest` (31 items) plus automatic registry/lock; CI matrix, profile checks, external evidence, and advisories are separated; **only `required.checks` block**, advisories do not impersonate blocking.
- A waiver may only be read through base `GATE_ANCHOR_SHA` or `--local-dev + HEAD~1`; the owner must be in `governance.owners`; missing base, old ancestor, self-written, or unrelated targets are rejected.
- Shadow is not a second gate: `shadow-only` is the same kernel's `--shadow` switch; it is not required and does not block. Enforcement needs a separate platform decision.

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
| Reversed docs | Docs still said "codepoints / old history exception / no key needed" | Docs updated with implementation; residual dead references/P2s are recorded, not called clean |

Two platform issues **cannot be fixed by code**: a same-name required check can be spoofed by a candidate push (F01); required contexts come from candidate-editable `ci.yml` (F04); and a solo owner with no second reviewer needs a temporary protection window (F06). Our answer is therefore: **do not enable enforcement**; publish the shadow artifact and evidence, and let platform mechanisms decide.

## 3. Reproducible contract and evidence

- **37 gate self-test modules** (`tools/gate/*_selftest.py`) pass on the final tree; each key fix landed with positive/negative/mutation fixtures before the code change.
- **GateManifest** has 31 items, `manifest --check` rc0; declared set = executed set = CI set; the lock matches `HEAD` (an intermediate commit once changed the battery fixture without regenerating the lock, making HEAD fail its own `manifest --check` rc1; an audit caught it and it was fixed).
- **CI**: the six required contexts `portable` 3.10/3.11/3.12, `secrets`, `full`, `evidence` are green; `gate-shadow` runs successfully and its artifact is non-empty (1963B in the final verification), with `data_subject` passing all 7 probes.
- **Quality**: `quality_checks.py` over 185 files, DEBT now=0, grandfathered=0, hard_fail=0; no threshold changes or `noqa` used to buy green.
- **Baseline**: `docs/TEST_BASELINE.md` is generated by `gen_baseline.py`; both rows (local HOME and empty HOME) match column by column (legacy 9/0/0, contracts 9/0/9, smoke 96/0/9, cases 31/0/3/34, RC=0); `--check` rc0.
- **Name hygiene**: tracked 479, scanned 479, aliases 10, hits 0; aliases are HMAC entries plus a canary; wrong/missing key gives rc2.
- **Shadow artifact**: `gate_result.json` carries mode/head/anchor/counts/items; `rc=2` UNVERIFIED items (external CI contexts, control-plane changes) are kept honestly, not folded into PASS; a successful shadow workflow is not a gate PASS and is reported separately.

Re-run (with `GATE_NAME_ALIAS_KEY`; without a key the name check fails closed rc2):

```bash
git clone https://github.com/ohtokaah-sys/qing-plugins.git
cd qing-plugins
export GATE_NAME_ALIAS_KEY=...   # local/CI secret only; never in the repo
python3 -m tools.gate.manifest --check
python3 tools/check_name_hygiene.py
python3 tools/quality_checks.py --root . --baseline tools/quality_baseline.json \
  --thresholds tools/quality_thresholds.json --assert-debt
python3 tools/gen_baseline.py --check
python3 tests/generalization/attack_battery.py --tree . --gate
```

## 4. The audit method also needs a contract

We no longer accept "one single-session review said 0 P0/P1, so ship it". We used:

- Multiple independent sessions in parallel, each bound to **one** model; internal models can read local read-only audit material, external models receive only sanitized packs (`sanitize_accept.sh --strict` RC0; no keys/internal addresses/unredacted originals).
- Model failures, timeouts, and empty content are recorded as "no model opinion" and **do not count as pass**; model opinions are advisory and are verified locally.
- Convergence rule: **no P0/P1; ambiguous P1/P2 counts as P1; proceed only when a majority of valid models says only P2 remains**. Each finding becomes a mutation fixture before the fix; after the fix, rerun and recheck.
- The audit clone must be a **clean clone**; dangling objects/old refs in an old clone are not public history (this caused a false old-blob finding once, corrected by a clean clone).
- Privacy is handled "as clean as possible": fixing HEAD is not enough; old digests/hints/merge authors in public history are handled too. The old repo is renamed to a private archive for the audit trail; the new repo is rebuilt with clean single-commit history.

This is not "audit until nothing is found"; it is: **within the declared scope (shadow-only), known P0/P1 are cleared, every finding has evidence and a fixture, and remaining P2s/platform residuals are accounted for, then stop.**

## 5. Limitations and things not proven

- **Enforcement is not enabled**; F01 same-name required-check spoofing, F04 candidate-editable required contexts, F06 solo-owner window, and F10 first-push platform behavior remain residuals. "Shadow green" does not mean "a merge is blocked by the gate".
- We do not claim "any repository/any language": beyond Python plus a minimal shell adapter, JS/Go etc. return `UNVERIFIED(no-adapter-for:)`; only cells actually measured in the portability matrix are marked tested.
- The name-hygiene key lives in CI secret/local env; a public fork PR without the secret makes the check fail-closed (UNVERIFIED); such UNVERIFIED is not PASS.
- When the shadow workflow and CI start concurrently, external contexts can be UNVERIFIED due to a race; that is known shadow semantics, not folded into pass.
- Model audits are not mathematical proof; a majority can be wrong, and final judgment still rests on locally re-runnable evidence and a human decision. Every number here is tied to a final command readback; unverified numbers are not written as verified.

## References

- Repository: <https://github.com/ohtokaah-sys/qing-plugins>
- The old history exists only as a private archive for audit traceability and is not publicly accessible; the public repo keeps only clean history.
- Related upstream catalog PR (public): <https://github.com/NousResearch/hermes-agent/pull/173487>
