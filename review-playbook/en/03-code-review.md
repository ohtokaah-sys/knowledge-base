# 03 · Code Review: Turning Opinions into Executable Actions

> Core criterion: **Only act on a finding that can be backed by a command-line output.**
> Changing code for speculative findings is trading real defects for hypothetical ones; and the reviewer's "potential risks" have unlimited generative capacity—chasing them never converges.

---

## 1. Division of Labor Between Code Review and Design Review

| | Design review (02) | Code review (this chapter) |
|---|---|---|
| What is asked | Is this decision correct | Is this implementation consistent with the decision |
| Main defects | Wrong premises, wrong boundaries, wrong cost assumptions | Dead code, empty-pass PASS, concurrency races, silent degradation |
| Criterion form | Argument + assumption table | Command-line output + line numbers |
| Convergence | Qualitative convergence + closure ruling | 🔴 cleared + both ledgers at zero |

Both share the same "finding grading + three-way triage + fix everything," but **code review has one additional hard constraint: verifiability**.

---

## 2. Five-Step Loop (Parallel, Not Serial)

```mermaid
flowchart LR
  N1[① Self-review<br/>syntax/line count/compare against design] --> N2[② Parallel review<br/>sub-agent + internal tenth man]
  N2 --> N3[③ Merge findings<br/>overlap=strong signal unique=blind-spot fill]
  N3 --> N4[④ Fix everything<br/>no filtering]
  N4 --> N5[⑤ Re-review<br/>confirm only 🔴 cleared]
  N5 -.->|same-family new dimension| N2
```

### Step 1: Self-Review (Immediately After Writing)
- Syntax: `python3 -m py_compile` / `bash -n`
- Line count, entry points, dependencies
- Ask yourself one question: **are all the core functions required by the design implemented** (not "does the code look right")

> Self-review only checks **form**. Its value is filtering low-level errors, not discovering design defects. Any process that lets self-review judge "is the logic correct" will degenerate into self-confirmation.

### Step 2: Parallel Review
Two tracks start **simultaneously**:
- **Sub-agent review**: give full context, require 🔴🟡🟢 grading with line numbers per item;
- **Internal tenth man**: review line by line yourself, find blind spots/omissions/design defects.

Why parallel: serial execution lets the second track be anchored by the first track's conclusions.

### Step 3: Merge Findings
- Overlapping items = strong signal;
- Unique items = complementary blind spots;
- Output the **complete** problem list (including false-positive candidates).

### Step 4: Fix Everything
Iron rule: no filtering. 🔴🟡🟢 not one missed. After fixing, re-review to confirm **no new 🔴**; 🟡🟢 just need to be registered under the three-way triage (fix / record / false positive).

> **Do not write convergence as "zero new findings"**—minor blemishes have unlimited generative capacity; chasing zero is structurally impossible. For the correct criterion see Section 7.

### Step 5: Minimum Independence for Re-Review
When the same session both fixes and verifies, at minimum you need:
1. **Two-state fixture**: old implementation FAIL / new implementation PASS, and the tampered state must be able to fool the old implementation;
2. **Review artifacts from a different executor** (different model/different source); zero external spend is fine too.

Only "I read it, I think it's right" does not count as independent—you will inevitably be asked "you fixed it yourself and accepted it yourself, is that independent enough."

---

## 3. Triage First: Seven Types of Findings Are First Split by "Can You Paste a Command"

| Type | Identification | Fixed action |
|---|---|---|
| **Conditional phrasing** ("if… then…") | That "if" is the reviewer's assumption | Run a command first to falsify the premise; if the premise does not hold, judge as false positive, **do not fix code, and do not acknowledge limitations in comments** |
| **"Paper check" accusation** | Says "it only judges source text; writing a comment passes it" | Find the accompanying sandbox fixture. Criterion: does the fixture assert on **runtime logs** or on `$0`—the former is a real criterion, the latter is paper-only like grep |
| **Independent review conclusion** | Claims "still does not hold after cross-validation" | Read the `model` field of the artifact JSON first; **running the same model three times = three copies of the same evidence** |
| **Finding body requires key lookup** | Ledger key does not match the body | Verify with `sha256(kind\x00text)[:16]`; mismatch means the text was rewritten—investigate before writing off |
| **Concurrent global state tables** | Only fixes "missed cleanup" | Ask four questions per table: who writes / who clears / is the key still alive at write time / does the cleanup path have an owner fence |
| **Empty-pass PASS** | Candidate set empty yet PASS | `n = len(candidate set)`, `n == 0` gets a separate exit (SKIP/INDETERMINATE, exit code distinguished from PASS); acceptance uses **two-state fixture** |
| **Finding lands on a currently executing script** | Editing while running | `pgrep -af` or `/proc/<pid>/fd` hit ⇒ no edits in this window; can only write "false positive/design/deferred" |

---

## 4. Three-Way Triage of Review Opinions

`passed: false` ≠ "the code has a problem." In three rounds of actual testing, of 7 findings only 2 were real defects; the rest were speculation re-sent in different wording.

| Class | Identification marker | Disposition |
|---|---|---|
| **Verifiable** | Gives line numbers, `grep` can confirm on the spot (dead code, `open()` without `with`) | Fix; retest return codes before/after match baseline |
| **Already neutralized upstream** | It assumes a path is reachable, but upstream conditions already reset/catch it | Trace code to give counter-evidence line numbers, judge "not accepted + basis," **do not fix** |
| **Speculative** | Contains "appears / possibly / suggest," no line-number evidence | One sentence of reasoning per item, **do not fix** |

**Corollary**: The number of items in a review report is not the workload. To report workload, report **the number of deduplicated same-root-cause groups**.

---

## 5. Changing Code ≠ Closing the Case (The ledger is in the queue, not in the code)

Automated review writes findings into a todo queue, **with no automatic closure**. Without explicit write-off, the patrol re-reports them verbatim every day, making it look like "fixing had no effect."

Four steps, none may be skipped:

1. **Get the key**: one review often lands multiple keys; look at the same batch together.
2. **Check item by item**: only when **every** finding within that key has been disposed may you write off.
3. **Write off**: fixed order **fix first → re-review (content sha has changed, mandatory re-review) → then write off**; note references the re-review conclusion.
4. **Re-run the patrol**, confirm that 🔴 is gone—**not running this pass = fake closure**.

### 5.1 Verdict Vocabulary (Choose one of four, no invented terms)

| Verdict | What must be attached |
|---|---|
| **False positive** | One reproducible counter-example command + echo output |
| **Fixed** | Commit or `file:line` |
| **Design** | State clearly why it is acceptable (which upstream guarantee prevents that path from occurring) |
| **Separate case** | **Must write a new ledger id**, and create that case in the same round; no id = the entry hangs in the air |

### 5.2 Two ledgers: closure means both reach zero at the same time

- **Disposition table**: what was "judged" for each finding;
- **To-do queue**: "how many items remain unclosed."

Fill only the disposition table → the queue still reports unclosed items; close only the queue → the disposition table still says "undetermined." **Both numbers reach zero at the same time**, each echoed on its own line.

### 5.3 Write the closure basis to the ledger first, then close

Before batch closure, append "key → basis command → echo summary → disposition label" to the **persistent ledger**.
One-off scripts written in a temp directory get cleaned up; come back the next day and only the conclusion remains, with no basis—the only legitimate exit then is to **rerun the probe**, or mark `[not retested · evidence cleaned up]`. **Filling in notes from memory is not retesting, it is fabrication.**

> Red that existed before the change: run the same probe against the original implementation to confirm, and state explicitly in the report "equally red before the change." Omit it, and you make it look like you introduced it.

---

## 6. Tiered disposition: do only what is necessary

**The total unclosed count is not a workload metric**—the queue is continuously produced by automated review, and clearing by suggestion level never catches up. In one measured run of 420 items: security 25 / pure suggestions 69 / robustness 326.

Nor can you directly accept someone else's "N must-fix items"; first break it down with three questions:

| Question | What is required |
|---|---|
| **Number** | Accept only the queue tool's first line verbatim, not a second-hand summary |
| **Basis** | Is it a tiered result, or the reviewer's raw output |
| **State** | Sample 8–10 items and check for "code already changed, ledger not closed" |

Three fixed tiers, **assigned in the first round; acting without tiering is a violation**:

| Tier | Criterion (any one hit) | Action |
|---|---|---|
| **Must do** | `kind=security`; contains secrets/credentials/injection/privilege escalation/unauthenticated access/path traversal/command execution/SSRF/data corruption | Fix after item-by-item verification |
| **Must do (paper-tiger type)** | Always returns 0, hardening code never called, never triggers, silent failure, **pass-by-empty PASS** | Fix first—they make the gate look green |
| **Archive** | Suggestion class, robustness, naming, comments, boundaries with no trigger surface | Batch close, `[archived · tiered disposition]`, **do not read item by item** |
| **Pending** | The few whose keywords do not match | Look at them individually; do not force-fit |

Three rules of discipline:
1. Report only the **must-do** count, and state "the total includes N suggestions that can be ignored"—reporting only the total = inflating the workload.
2. **Archived ≠ fixed**: state explicitly in the report "queue 0 ≠ debt 0."
3. Turn the tiering logic into a script (keyword table + JSON output), reuse it next time, and do not rely on ad-hoc judgment.

### 6.1 Derived-card gate: a finding ≠ a ticket

| Situation | Disposition |
|---|---|
| Verifiable + must do | If it can be fixed on the spot, fix it on the original card; open **one** card only if an independent batch is needed |
| Verifiable + archive | Record as an observation item, **open no card** |
| Speculative | Archive with a one-line reason, **open no card** |
| Self-verifiable in 5 minutes | Self-verify, write the conclusion, **open no card** |

Iron rule: **a fix card does not derive a "re-review" card, and after re-review no "re-fix" card is derived.** Measured: a single-topic chain in one day opened 5 cards / about 3.9 h worker, of which 2 were purely derived.

---

## 7. Convergence criteria: write them on the severity curve, not as "zero findings"

| Criterion | Content |
|---|---|
| **Primary criterion** | 🔴 cleared to zero |
| **Secondary criterion** | 🟡🟢 all registered (fixed / recorded / misjudged) |
| **Stop criterion** | The same criterion family derives no new dimension for two consecutive rounds |
| **Not convergence** | "Stop sending for review" (marginal return exhausted) ≠ "ceiling reached" |

**Handling a moving target**: the same card is returned by the same class of problem for **≥3 rounds**, and each round is "a new syntactic variant of the same criterion family" ⇒ judge it a moving target, **change the acceptance basis**, and stop patching rules item by item (the number of unenumerated variants is structurally unknowable).

Four fixed steps:
1. **Compile a frozen corpus**: the original text of each item named in each round + expected verdict + source round, with 3–5 **counterexample locks** placed in the same batch;
2. **Run the baseline first** and record `X/N` (also the criterion for "whether to take over a running worker");
3. **Fix only against the corpus** until `N/N PASS` + old fixtures do not regress (red-green semantics unchanged);
4. **Freeze the corpus**; new variants outside the corpus are recorded as RESIDUAL (non-blocking, no follow-up card).

Report two numbers: the number of specific known-uncovered items (write 0 if none, **do not write "fully covered"**) + the number of follow-up cards. **Do not write RESIDUAL as "fixed."**

---

## 8. Changing a resident service / changing an existing mechanism: two prerequisites

### Resident service (listening port / gateway plugin / systemd)
It runs **old code loaded at startup**. Answer two questions before acting:
1. Who can restart it?
2. After restart, how do you verify it (endpoint + expected value)?

If you cannot answer ②, do not change it; when there is no restart channel, write the status as "code changed, pending restart to take effect," **not "fixed."**
To locate ownership, **do not use `pgrep -f`** (it matches your own command)—use the inode in `/proc/net/tcp` to look up `/proc/*/fd/*`; if you cannot find it = the owner is not you, do not guess and do not kill, hand off "needs restart."

### Reworking an existing mechanism
Read the implementation first. **When the docs say A and the code does B, suspect the docs by default**; two implementations of the same semantics = a structural defect, unify the criteria before changing behavior. The probe must use a path that **does not exist**, otherwise it is masked by content sha deduplication.

---

## 9. Review cost curve (deciding when to stop)

| Round | Typical output | Conclusion |
|---|---|---|
| Round 1 (subagent + internal) | Most real defects | Must run |
| Round 2 (re-review) | About 1 verifiable item | Worthwhile |
| Round 3 | About 0 real defects | Marginal return ≈ 0, close |
| Round 4 onward | All wording variants | Stop, switch to a frozen corpus |

Mechanism reason: **the review key is the whole-file sha**—change one line and all prior conclusions are void, requiring re-review; but re-review by the same model has diminishing returns. So the correct rhythm is "accumulate changes, fix them all at once → review once → close," not "change one spot, review one spot."

---

## 10. Self-review gap annotation (part of honesty)

Parts not covered by self-review must be **proactively marked** in the delivery notes, rather than waiting for others to find them:

```
Self-review coverage: syntax, entry points, dependencies, main paths
Self-review not covered: concurrency races, exception branches, cross-process state, performance limits
External review coverage: the above uncovered items + alternative implementations
```

Criterion: **"self-reviewed" without marking gaps = overstated coverage**.

---

**Criterion for this chapter**: The quality of code review is not judged by "how many items were found" but by **"of the items acted on, what proportion are real defects"**. If the real-defect rate does not rise, the review is generating noise, not finding problems.
