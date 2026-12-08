# 06 · Hooks and Gates: Giving Rules an Enforcer

> In one sentence: **criteria as pure functions + carrier-layer compliance + instrument reuse + replay calibration; the shadow period is not a calendar, it is a data volume.**
> Criterion: **A prompt is not a gate.** "The spec says it must" ≠ there is an enforcer. A clause without mechanical criteria = paper.

---

## 1. The Three States of a Rule: Paper / Annotation / Interception

| State | Form | Failure mode | Applies to |
|---|---|---|---|
| **Paper** | Written in prompts, docs, meeting minutes | The enforcer is the person who might violate it → silent failure | Only for value-judgment cases |
| **Annotation** | Mark at the exit (⛔/⚪ + reason) | Ignored by the reader | High cost of false trigger, complex semantics |
| **Interception** | Block before the action + give an alternative path | Too many false blocks → gets turned off | Criteria determinate, cost symmetric |

**Upgrade path**: paper → annotation → interception, one level at a time, and after each upgrade observe the false-mark rate. **Jumping straight from paper to interception = high probability of being turned off within a week.**

---

## 2. Eight Kinds of Enforcement Points (Where the Hooks Are)

| # | Enforcement point | Can do | Cannot do | Typical use |
|---|---|---|---|---|
| 1 | **pre_llm_call** | Read-only state, inject one line of context | Cannot block tools | Inject "window start / open items / pending sync count / interaction check" |
| 2 | **pre_tool_call** | **The only place that can truly block an action** | Cannot see the action's execution result | Destructive operations, privilege escalation, cost, pre-write validation |
| 3 | **post_tool_call** | Observe, keep accounts, trigger supplementary actions | Cannot undo what has happened | Auto-persist, audit trail, re-deliver after a missed send is detected |
| 4 | **transform_tool_result** | Rewrite tool returns | Easily contaminates evidence | Injection defense (isolate untrusted content) |
| 5 | **transform_llm_output** | Can only annotate/rewrite output | **Cannot claim "interception"** | Exit gate: insert ⛔ when a claim lacks evidence |
| 6 | **pre_verify** | The last self-check before replying | Late timing, cannot prevent tool side effects | Check "does this turn have verification evidence" |
| 7 | **pre_gateway_dispatch** | Rewrite instructions before message dispatch | Entry point only | Model switching, command routing |
| 8 | **State-change hooks** (create card / transition / submit) | Validate before a state-machine change | Does not cover ordinary tools | Required fields on the card face, acceptance checklist freeze |

> **Where G3 comes from**: only kind 2 is "before the action." Kind 5, however strong, is still just annotation. **Calling an exit annotation "blocked" is a violation.**

### 2.1 Four Engineering Constraints on Hooks

1. **Only one transform_llm_output consumer**: when multiple plugins contend for the same exit, the first in alphabetical order to return a non-empty value takes exclusive ownership and the rest are displaced. New exit gates are always built as "orchestrator phases," never as new transform plugins.
2. **No business criteria inside hooks**: criteria are extracted into pure-function modules that can be unit-tested and replayed. The plugin only does "take input → call criteria → execute action → keep accounts."
3. **Hooks must keep accounts**: every judgment writes one JSONL line (gate / verdict / reason / input digest / time). No record = no replay, no false-mark rate.
4. **Hooks must not carry their own release codes**: signing authority lives outside the gate (with a human). Anything needing a human nod goes through a one-time confirmation code bound to the original command; **a gate that issues its own codes = a rubber stamp.**

---

## 3. Plugin Categories (Reference: 40 in One Mature Implementation)

| Category | Representative count* | Representatives | What it blocks / annotates |
|---|---:|---|---|
| **Safety and destructiveness** | 4 | destructive-gate / l0-safety-guard / private-read-guard / pip_tmp_guard | Deletion, write-protected disks, sensitive-directory reads, dangerous install paths |
| **Evidence and claims** | 5 | rule12a-verify-gate / conclusion-anchor / review-mode / writing-verify-gate / doc-exit-gate | "Done / fixed / synced" with no echo → ⛔ |
| **Writes and memory** | 5 | write_file_hook / memory-forbidden-gate / memory-supersedes / s2d-autoverify / adr-meta-autofill | Write trail, memory forbidden zones, auto-verify after file changes |
| **Delivery and media** | 4 | media-delivery-gate / media-miss-reshoot / output-orchestrator / url-autosave | Path validation, re-delivery of missed sends, exit orchestration |
| **Orchestration and task cards** | 6 | handoff gate / conclusion gate / self-review gate / checkpoint gate / scheduled-task creation gate / authorization gate | Duplicate execution after assignment, conclusion card without acceptance checklist, checkpoint without summary |
| **Injection and privacy** | 3 | injection-guard / private-read-guard / memory-forbidden-gate | Untrusted-content isolation, sensitive material |
| **Style and interaction** | 5 | voice-style-inject / clarify_guard / intent-drift-guard / mode-gate / mode-1a-scan | Speech rules, ambiguity clarification, intent drift |
| **Observation and operations** | 8 | system_prompt_stability / kwargs_probe / web-search-logger / effort-inject / main-chat-model-switch / memory_summary_hook / context_injection / web | Cache stability, logs, model routing |

> Basis: 40 plugin directories measured on 2026-12-07 (including 2 disabled-but-retained and 1 empty directory). *Representatives may be cited across categories (the same plugin serves two category duties), so **summing the categories double-counts**; the deduplicated total is still 40. **Do not copy the count**—30 of the 40 are long-tail adaptations. **Merged by function there are only four categories** (destructive interception / claim verification / write trail / exit annotation); the 8 categories in the table are "management domains," and the four and the eight are not the same dimension—don't count them mixed together.

## 4. G1–G5: Only Passing All Five Qualifies as a Hard Gate

| Code | Question | If It Fails |
|---|---|---|
| **G1** | Is the input **actually available** in this round's context/state? (tool calls, state store, files, git) | Downgrade to a prompt clause or a reconciliation item |
| **G2** | Is the criterion a **deterministic string/set comparison**, not an LLM judgment? | Downgrade to a nudge (annotation) |
| **G3** | Is the trigger point **before the action**? | Annotate at the exit; do not call it interception |
| **G4** | Are the costs of false triggers and missed releases **symmetric**? | Asymmetric ⇒ annotate only, do not block |
| **G5** | Is the LLM used **only when semantics cannot be mechanized**, and with confidence marked? | If it can be mechanized, don't use an LLM |

**Measured baseline**: Of 82 violation candidates, only about 16 qualify as hard gates (82 = the number of violation candidate clauses from one batch scan; 16 = those passing all of G1–G5 when scored item by item; the sample is a single team's specification and is not universally applicable). **"Not qualifying" is not failure — it is choosing a lower-layer carrier.**
A gate forced into a block will be switched off entirely the next time it falsely intercepts — worse than having none.

---

## 5. Carrier Layer: Putting It in the Wrong Layer Means Wasted Work

| Layer | Capability | What Goes Here |
|---|---|---|
| **Context injection** | Read-only, add one line | "The system remembers for me": window start, open items, pending sync count |
| **Pre-action interception** | Truly blocks | Destructive, privilege-escalating, cost, pre-write |
| **Post-hoc observation** | Accounting/compensation | Reconciliation, missed-send retry, automatic verification |
| **Exit annotation** | Can only annotate | Claim gate, style gate, sync gate |

**Layer-selection criterion**: First ask, "When this error occurs, is there still a remedy?"
- Remediable (reversible) → post-hoc observation suffices;
- Irremediable (irreversible) → must intercept before the action;
- Unclear → exit annotation + human review.

---

## 6. Three Shared Instruments (Missing One Means You Cannot Claim "Done According to the Methodology")

| Instrument | Function | Minimal Implementation |
|---|---|---|
| **Decision record** | One line per decision, for replay and statistics | `gate_decisions.jsonl` (gate / verdict / reason / input summary / time) |
| **Policy file** | Hot-change behavior without changing code | `gate_policy.yaml`: `mode: off|shadow|live` + per-gate entries + thresholds |
| **Replayer** | Replay criteria against historical output, compute trigger rate and mislabel rate | Input historical messages, output "N hits / window days / sampled mislabels" |

### 6.1 The Replayer's Kind List Must Stay in Sync with the Criteria Module

When adding a criteria family, changing only the criteria module and not the replayer's kinds list ⇒ that family's replay is **always 0 hits**, and the report looks like a false green of "never triggers."

Measured: a new family initially tested at 0 hits; after adding the kinds, 25 hits over 30 days ≈ **0.83/day**.

**A calibration report is only complete with three fixed items**:
1. Triggers/day (write the window days in both numerator and denominator);
2. Admission ceiling (annotation type ≤40/day);
3. Sampled mislabels (10–50 items manually classified as "genuine claim / quoting someone else's words / hypothetical description").

Writing only "ran the replay" = not calibrated.

---

## 7. Five Gates to Go Live (The Correct Standard for the Shadow Period)

| Gate | Practice | Who |
|---|---|---|
| **1 Criteria as pure functions** | Decoupled from the plugin, unit-testable, replayable | Implementer |
| **2 Replay calibration** | Run the last 30 days of real output, report "N triggers/day + mislabel rate from 50 sampled" | Implementer, **minutes** |
| **3 Shadow period** | **Skipped by default** (Gate 2 already estimates the mislabel rate); enabled only for the two exceptions in §7.1 | Implementer |
| **4 Admission line** | Annotation type ≤40/day, mislabels ≤10% before switching to `live` | Criteria decide mechanically |
| **5 Uninstall drill** | Set `mode` to off / delete the policy section, prove return to baseline with the same fixture batch | Implementer |

### 7.1 Why "7-Day Shadow" Is Wrong

Treating the shadow period as a calendar exercise = letting an already-written gate idle for a week, while real violations continue to occur during that week.

A real-time shadow is necessary only in two cases:
1. The criteria depend on **input forms that appear only online** (new hook parameters, new platform fields), data absent from historical replay;
2. The criteria must observe **long-cycle** effects (e.g., "is it bypassed after 7 days") — this is an audit item, not a go-live item.

Everything else follows "replay calibration → go straight to live." **"Wait 7 days/30 days and see" is not rigor; it is substituting time for evidence.**

---

## 8. Three Liveness States: Configured ≠ Triggered ≠ Judged

| State | Criterion | False-Signal Form |
|---|---|---|
| ① **Enabled** | Name is in the enabled list **and** a manifest (listing hooks) exists in the directory | Directory only / key only ⇒ silently not loaded, zero errors |
| ② **Triggered** | arm / trigger lines exist in the log | No verdict after arm = only warmed up, never judged |
| ③ **Judged** | pass/fail/block lines with a **real session id**, and that id matches in the session store | All `s1/s2`, `test-*` fixture replays; two consecutive lines for the same message = hook triggered over multiple rounds, not two real traffic events |

Only two conclusion phrasings are allowed:
- "**Real verdicts exist; the gate is alive**"
- "**N triggers, zero verdicts; paper tiger**"

"Has logs, has config, looks like it's running" is not a conclusion.

> Before writing any "only N lines / N triggers" in a report, run `wc -l` / `grep -c` and paste the echo. Impression-based line counts lump fixture loops and real traffic into one pot — **leaving a wrong number in a delivery document is worse than giving no number**.

---

## 9. Multi-Condition Criteria: First Locate "Which Condition Blocks First"

When a criterion has the form `A ∧ B ∧ C`, the most conspicuous condition is often not the one that blocks the real sample.

Method: feed **the actual text of this round's real failure** into **the function exported by the criteria module itself**; never copy a criterion into the probe.

Measured form: the claim gate's criterion is "hits the claim word list ∧ the object is not found in the evidence," but the word list only includes "already + action verb"; the real failure samples (denied capability, material not on disk, comment causing no effect) hit none of them ⇒ the branch never executed. At this point, changing the "zero tool calls" condition = fixing a problem that was never reached.

**Reports must include a control group**:
```
6 real samples, 0 hits; control sample "port already closed" hits
```
Writing only "did not trigger" makes it impossible to distinguish "wrong criteria" from "wrong samples".

---

## 10. Coverage matrix: answering "is there a gate for this kind of claim now"

Don't read plugins one by one and guess. Pull three columns at once:

1. **Candidate set**: enabled list + the exit orchestrator's phases (exit gates are mostly phases; they can be alive even when not in the enabled list);
2. **Fill row by row**: `mode` takes the effective value from the policy file (not the code default); criteria constants + `file:line` read live; trigger point (can block / can only annotate);
3. **Conclusions sorted by failure category**, not by plugin: long-form style / doc sync / code state / short capability-and-existence assertions, one row each marked "gated/naked".

A naked cell is where the next gate should grow. Common naked cells: "I can't do X / the material isn't on disk / this config doesn't take effect" in short replies—they are neither long-form, nor mention docs, nor carry code paths, and no exit gate in the chain covers them.

---

## 11. Coverage/reconciliation gates: whitelist + set difference + exemption-rot protection

To answer "is everything that should be governed actually governed", the only shape that converges:

1. **Whitelist enumeration + realpath set difference**, not "exclusion-scan the whole disk"—exclusion lists can never keep up with subsystem growth.
2. **A catch-all bucket is mandatory**: "anything undeclared is not checked by default", and write the cost down as discipline; without a catch-all bucket, classification never reaches "unclassified 0".
3. **Exhaustiveness run assertion**: run the classification function over the full enumeration, assert `unclassified == 0` and paste per-bucket counts. The value is in catching your own classification holes.
4. **"Genuinely doesn't need checking" must have an exit**: every exemption entry has three fields `reason` (<20 chars ⇒ invalid) / `owner` / `expires`. **An exemption with no expiry = permanently muted = gate rot.**
5. **Closure is double zero**: `update=0` **and** `uncovered=0`. Reporting only the former = only proving "what's registered is still there".
6. This kind of gate naturally fails G3 (post-hoc reconciliation); the only carrier is an exit annotation + rc=1; **calling it "already blocked" = a violation**.

---

## 12. Fail-safe gates: there must be an out-of-process enforcer

What it blocks is "**the stop that should have happened didn't happen**": disconnect when nobody is present, halt the batch on timeout, stop at the usage cap. The failure mode is **the state stays on** while every health check reports normal—the most expensive kind of false green, because it burns money and quota and shows no red light.

Four design points:

1. **The enforcement point sits outside the thing being stopped**. An in-process loop will hang, will be overwritten by later changes, will be swallowed by `except: pass`. Use an independent scheduling unit + timer, reading **two surfaces**: the state surface (is it running) × the heartbeat surface (is anyone using it). **The two surfaces contradict ⇒ candidate violation.**
2. **Three anti-false-kill measures** (drop any one and the gate gets turned off):
   - Probe unresponsive ⇒ **take no action**, log `probe_fail` and return non-zero; "stopping an already-stopped service" disguises a real fault as a successful remediation.
   - Peer field missing ⇒ judge "**cannot determine**", take no action. `is None ⇒ UNKNOWN`, ⛔ never write falsy checks (`if not should_run` treats `None` as `False`, killing sessions in use).
   - **Execute only after N consecutive (≥2) violations of the same kind**: the counter lives in its own file, reset to zero after action. "Candidate" and "violation" share the same counter—each two-surface contradiction counts once, and only at N is action taken.
3. **Choose "restart the unit" as the remediation action, not "kill the process"**: the former rebuilds state from the startup parameters and leaves logs.
4. **Both violation lines and action lines append to the gate's own log** (with timestamp + actual criteria values), otherwise afterwards you can't tell "the gate acted" from "the service exited on its own".

Counterexample: a watchdog written as "restart whenever `/health` reports connected=true"—that also holds while a human is using it normally, equivalent to killing the session every few minutes. The criterion must be the **contradiction** (running × nobody using), not a single-surface state.

---

## 13. Click tax → absorption regime

For gates whose criterion shape is "identifier field changed ⇒ red ⇒ wait for a human to click confirm", as long as that field **changes on its own through normal flow** (version bumps, regenerated artifacts), the red light inevitably becomes permanent ⇒ people learn to ignore it ⇒ the gate goes to zero.

**User's framing: spending attention on things that don't need it is a cost.**

Four-piece retrofit:
1. **Change the criterion's question**: don't ask "did anything change", ask "**is there an absorption record**". Red means exactly one thing: someone bypassed the closing chain and edited a governed file directly.
2. **Absorption must carry provenance**: `--accept` requires `--because <source label>`, rejected if missing; the log appends `{at, file, field, old, new, because}`. A stamp with no source = a rubber stamp.
3. **Signal grading**: low signal (version number) logged as `noise`; high signal (renames affecting routing, types, disappearance) logged as `high` and flagged ⚠️ separately. A disappeared file with no archive record is always red.
4. **The absorption point hangs on the existing closing chain**: humans don't intervene at all; the summary is compressed into one line stuffed into the existing daily report/table, **not a separate list for humans to read**.

Same-family trap: the comparison scope includes "naturally drifting columns" (access counts, last-used time) = permanently false red. Compare **structural fingerprints** instead (set + names + versions + trigger-word counts + size + types), demote drifting columns to 🟡 with rc=0.

---

## 14. Cost/usage guardrails: visibility before hard interruption

- **The first version always "reports numbers", never "cuts off"**: add one line at the top of the existing daily report—previous period usage + current cumulative. Granularity "waste at most one period" (daily granularity).
- **The failure mode of hard caps**: they can't distinguish "actively in use" from "forgot to turn it off", legitimate long tasks get killed mid-way, and the trigger moment is unpredictable ⇒ the user turns the whole gate off and the guardrail goes to zero.
- **To have hard interruption, first answer "how do legitimate long tasks survive"**: if you can't state the criterion, don't build it. There is only one acceptable shape—stop based solely on "**no-activity heartbeat > threshold**", never on total session duration.

---

## 15. Four counterexamples (copying them is stepping on them)

1. **Treating the prompt as a gate**: the spec saying "must" ≠ there being an enforcer.
2. **Using "I remember running it" as evidence**: exit gates only recognize machine marks the mechanism itself stamped, not narratives.
3. **Criteria eat a cache but the input isn't in the fingerprint**: the conclusion depends on A, the fingerprint only strings B ⇒ A changes without re-judging, silent false green.
4. **Shadow and live written under the same key**: `shadow_block` and `block` must be accounted separately; mixed into one verdict, the mislabel rate can't be computed.

## 16. When There Is No Host Platform: Equivalent Forms

| Capability | With a host | CI/repository only |
|---|---|---|
| Pre-action interception | pre_tool_call hook | pre-commit / PR required check / branch protection |
| Context injection | pre_llm_call | Required section in PR template / bot homepage comment |
| Output annotation | transform_llm_output | Bot comment + pre-merge check |
| Decision record | Decision JSONL | CI artifact + dashboard |
| Hot policy changes | Policy YAML | Config repository + pipeline variables |
| Replay calibration | Replay of historical output | Replay of historical PRs + offline scripts |
| Fail-safe | Independent timer unit | External probe (independent of the monitored object) |

**Migration criteria**: Methods can be transferred; carriers must be localized. Transferring "G1–G5 + three states + net benefit" is more valuable than transferring a plugin suite.

---

## 17. Minimal Gate Checklist (If You Only Build Three)

1. **Pre-action for destructive actions**: delete/overwrite/push/change config → intercept before the action, require explicit authorization.
2. **Claims require evidence**: at the exit, detect "completed/fixed/deployed" with no command echo in this round → add ⛔.
3. **Write-protected volumes**: backup directories and read-only mounts → realpath check before writing (not string matching).

All three satisfy G1–G5 and can be replay-calibrated within half an hour.

---

**Chapter criteria**: Whether a gate is worth existing depends on only two things—**what it stops is a real problem, and someone knows when it has been turned off**. If the second cannot be achieved, the first will eventually fail as well.
