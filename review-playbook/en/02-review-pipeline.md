# 02 · Review Pipeline: From "Finding Problems" to "Deliverable"

> Core criterion: **Passing self-review ≠ ready to deliver. Missing external review report = not allowed to ship.**
> The reason is not that self-review is careless, but **the same pair of eyes and the same set of assumptions**. Problems that a real plan fails to surface after three consecutive reads get caught—three conclusion-changing omissions at once—by a model from a different source on the first pass.

---

## 1. Main Flow (at a Glance)

```mermaid
flowchart LR
  A[Draft] --> B[Internal tenth man<br/>ground truth: can this thing actually run]
  B --> C[External heterogeneous review<br/>methodology: what other explanations/alternatives exist]
  C --> D[Item-by-item adjudication<br/>three-way triage]
  D --> E[Fix all<br/>🔴🟡🟢⚪ fixed in one pass]
  E --> F{Hit ceiling?}
  F -- No --> B
  F -- Yes --> G[Convergence statement + delivery gate]
```

**One-sentence version**: produce the plan → internal tenth man (ground truth) + external tenth man (methodology) → fix everything → re-review → 🔴 cleared → ceiling reached → execute.

---

## 2. Four-Stage Check Before Submitting for Review (skip it and you waste a review round)

| Stage | Criterion in one sentence |
|---|---|
| **Scope check** | If you took on an upstream checklist, compare **item by item** against the body text; answering 3 of 4 questions is not "basically answered"—it is one question missed |
| **Version reconciliation** | Verbal round counts are not trustworthy; use the directory as measured ground truth (`ls <directory>` + filename grep); only when old wording is hit do you judge "not adopted" |
| **Reverse reconciliation** | The external auditor holds **the version you sent out**—check version before content; before citing their comments, first check which version they reviewed (models will cite line numbers from an old draft) |
| **Material layers** | Until the figures are fully read, writing "not mentioned in the material / zero coverage / absent throughout" is prohibited; facts inside figures get their own section |

**How to do version reconciliation concretely**: before each round of dispatch, put the "list of finalized files + first 8 hex digits of sha256" into the audit request header. The first thing to do on receiving the report: verify the sha. If inconsistent → the entire report is downgraded to "historical reference" and does not enter this round's adjudication.

---

## 3. Division of Labor Between the Two Reviews: Internal Reviews Coherence, External Reviews the Vehicle

| Dimension | Internal tenth man | External heterogeneous review |
|---|---|---|
| What it looks at | Coherence, omissions, consistency with ground truth | Vehicle choice, alternatives, industry practice, user perspective |
| Strength | Has internal context, can inspect code and configuration | No same-source assumptions, dares to say "this path should not be taken at all" |
| Blind spot | Will find reasons for the plan (same source) | Does not know internal constraints, may propose non-implementable suggestions |
| Output requirement | Node-by-node challenge + counterargument + one follow-up question | Must provide an "alternatives" section; picking faults alone is not allowed |

### 3.1 Blind Replication (judging whether a finding is a real problem)

**Only when N auditors who do not know about each other independently hit the same item does it count as a real problem**; if only one path insists, it may be the auditor's fixation.

Three preconditions:
1. The paths are **not given** each other's conclusions or the historical ledger;
2. The paths receive the **same version** of the material (identical sha);
3. At least one path is a model/team from a **different source** (three sessions of the same model do not count).

> Counterexample: compressing three outputs into "all agree it is not implementable"—this is false consensus; compressing into "basically feasible"—this swallows dissent. The correct approach is **to put the disagreement verbatim into the report, without weighted merging**.

---

## 4. Three Forms of External Review

| Form | Applicable to | Cost (measured basis) | Discipline |
|---|---|---|---|
| **Three models in parallel** (different vendors/different sources) | Pre-delivery gate, high-risk plans | 97–162 s / round; ¥0.12–0.21 / round (upper-bound estimate, not a bill) | Mutual ignorance; report persisted to disk + accompanying credentials (sha + time + 🔴🟡 count + spend) |
| **Intranet dual-model lightweight** (A full text + B targeted) | Routine plans, sensitive material not leaving the network | Cash ¥0 (own compute); B single pass 28–55 s | Capped at 3 rounds; only must-fix items accepted; read-only during review (record sha, report written back under the same sha) |
| **Single-model blind review** (different source) | Quick self-check, tight schedule | 1 round | May not claim "multi-party verification"; may only write "external single-point review" |

**The three-stage lightweight review** (can be copied directly):
- W1 Independent: A reads the full text; B answers only 4–6 targeted questions of ≤600 characters (to avoid long-text timeouts).
- W2 Classify: A judges each merged candidate as "must-fix / deferrable / false positive / needs human adjudication" + top5.
- W3 Short adjudication: send only the disputed items to B, ≤600 characters.
- At 3 rounds you must report; **do not continue running**.

> Timeout handling: if long text still times out after chunking → switch to small single-mechanism questions, **do not keep splitting by character count**; two timeouts are recorded as "unanswered", not fabricated.

---

## 5. Disagreement Adjudication: Vote Count Is Not Evidence

**Criterion: only blocking items that require changing modules / changing interfaces / changing the data model constitute "not implementable".**

| Blocking type | Definition | Handling |
|---|---|---|
| **Structural** | Touches the design itself (module/interface/data model) | Judge "not implementable", return for redesign |
| **Adjudication gap** | Undecided on paper (capacity, ownership of prerequisites, conflicting definitions, undecidable criteria) | Each must be rewritable as a binary choice that "requires no code and can be closed within half a day"; only those that cannot be rewritten are escalated to structural |

- **N paths all writing "not implementable" does not stack into a stronger conclusion**. Classify item by item; do not judge the batch as a whole.
- **Only items verified down to the line number are booked**: always check the model-given location against the original text (`sed -n '<L>p' <file> | cut -c1-140`); items that cannot be verified or whose meaning was amplified are marked "rejected/downgraded" with a mechanism reason; unverified items go only into "pending".
- **The same problem hit by N paths** is used only to adjust confidence and ordering, **not to count new items**.
- The adjudication table must have a separate "lead adjudicator's ruling" section, and state "if the most conservative reading is taken, it is not implementable; adjudicate first, then start work".

---

## 6. Finding Classification: Resource-Type / Form-Type / Definition-Type

When someone says "resources are sufficient, so everything can be implemented", first run the **survival test**: multiply resources by 4 and re-ask each item.

| Type | Definition | After multiplying resources | Handling |
|---|---|---|---|
| **Form-type** | Single-machine means propping up a cluster, one instance crashing takes down the rest, no scheduling | **Still holds** | Still blocking |
| **Definition-type** | Undecidable criteria, unowned prerequisites, mutually exclusive concurrency definitions, unowned attribution | **Unrelated to resources** | Still blocking |
| **Resource-type** | Purely due to insufficient capacity | Disappears | Downgrade to wording change, but check whether another real problem is pressed underneath it |

**Three disguises** (all frame form/caliber problems as resource problems):
- Not enough memory → actually the form is undecided;
- Model is slow so no concurrency → actually there is no call pool/quota/queue field;
- Not enough machines so serial execution → actually the shared service quota is the bottleneck (own compute can be bought, shared quota cannot).

**The only source for capacity arguments is the "environment baseline table"**: hardcoded memory limits become a table + formula (instance count limit = ⌊physical memory×0.9 ÷ per-instance limit⌋), with each row labeled with purpose and conclusion boundary. **Environment specs claimed in documents are items to be verified, not facts.**

---

## 7. Hitting the ceiling: criteria must be chosen by artifact type

| Artifact type | Ceiling criterion |
|---|---|
| Code / executable artifacts | Two consecutive rounds with no new 🔴🟡 (**deduplicated independent issue count**, not the red-dot count at the top of the script) |
| Design proposals / long documents | The above criterion is **unreachable**; use "closure determination field + qualitative convergence statement" |
| 🔴 concentrated in the same external dependency (requires root/sandbox/second-person review) | Finalize + file that dependency as a separate item |

Three disciplines:
1. **"Stop submitting for review" ≠ "ceiling reached"**: the former = marginal returns exhausted, the latter = criterion met. Convergence must be **explicitly declared**.
2. User nods "just stop here" → must write the four-piece "closure ruling" in the audit file itself: ① explicitly state the mechanical criterion was not met + why it is judged qualitatively convergent ② downstream citation prohibition (subsequent documents must not claim "audit has converged") ③ residual items marked one by one as unfixed/needs authorization/not measured + gate-closing conditions ④ ruling author + basis.
3. **The audit file is a long-term asset, the conversation is not**. If stopping submission is not written into the file, the next person will only see a pile of fixed items and a proposal with no conclusion.

---

## 8. Fix-everything iron rule

**All levels** (🔴🟡🟢⚪) appearing in the audit summary are fixed on the spot; batching and deferring is refused.

> **Boundary**: fix-everything targets "**all findings in one review report**". Suggestion-type items produced by automated scan queues (on the order of hundreds) go through Chapter 03's "tiered disposition" and are not read one by one—the two are not the same thing.

> Why even 🟢 gets fixed: grading is **disposition priority**, not **exemption permission**. The actual consequence of batching and deferring is "the first batch gets fixed, the second batch gets forgotten", and what gets forgotten is usually precisely the low-priority structural hazards.
> Exception: items requiring external dependencies (root/second person/procurement) go through Section 7's "separate item", but must be explicitly marked in the report; silently hanging is not allowed.

---

## 9. Reporting discipline after convergence

The deliverable itself must state clearly "**how far the audit has gone**"; put a **convergence status statement** at the top of the body:

```
Rounds: N rounds / M independent audits
Finding trend: 🔴 a→b→c, 🟡 d→e→f (declining/flat round by round)
Formal criterion met: yes/no (no→state the qualitative convergence reason)
Residual item classification: unfixed x / needs authorization y / not measured z (respective gate-closing conditions)
Why deliver now: one sentence
```

Run the consistency check once more before sending—**changing the proposal changes line counts/byte counts, and documents citing external statistics go stale immediately**.

---

## 10. Delivery gate: install "must have been audited before delivery" at the mandatory chokepoint

**Criterion: external audit is not "done when you want to audit", it is "must already have been done before delivery".**

Installation (three elements any organization can replicate):

| Element | Approach |
|---|---|
| **Trigger surface** | Documents whose filenames match `方案|设计|审计|ADR|评估`, and any similar documents entering the delivery package |
| **Enforcement point** | Installed on all **mandatory scripts** for outbound sending: no audit credential → refuse to send |
| **Credential** | Companion file: sha256 + time + 🔴🟡 counts + measured cost |

Three pitfalls to hit:
1. **Fix everything once, then re-audit**. The gate looks at sha: change one place→re-audit→change another place burns two extra rounds (¥0.2–0.5 + 100–150 s/round).
2. **Read the red-dot excerpt before judging "not cleared"**. The `🔴 N` at the top of the report often counts both the "confidence legend row" and the "confidence: 🔴low" at the end of each entry—that is a **grading marker count, not a defect count**. In one measured round, of 27 🔴, a dozen-plus were substantive items. Without distinguishing, you will chase a number that can never be cleared.
3. **How to deliver when not cleared**: explicit release is allowed, but the body must add an "unclosed items" section, writing one by one: which evidence is missing / why it can only be closed by measurement / at which step the closing condition falls / the fallback after falsification. And write one sentence: "**acknowledging the unresolved ≠ risk closed**". In the reason field write "can only be closed by measurement", not "time is tight".

> Guard against paper tigers: bypass rate >50% for two consecutive times → the gate automatically downgrades to warning-only. **An idle gate is worse than no gate** (it trains everyone to ignore warnings).

---

## 11. Three must-answers for mechanism-externalization designs (ask whenever the review reaches "move execution outside")

Trigger surface: external workers, independent processes, external scheduling (systemd/at/cron), sub-agents, third-party CLI proxy execution, external callbacks.

| Question | Criterion | What failure looks like |
|---|---|---|
| **Who enforces** | Does the new path load the **same** enforcer registry (same loader, same manifest, same ordered hooks)? | "Pre-validate once at startup"—runtime parameters are only determined later; pre-validation cannot compute them |
| **What if input is unavailable** | When there is no interactive channel, gates requiring human confirmation must **fail-closed** (block + leave a "needs manual confirmation" record) | "Auto-release / default allow / skip this hook" |
| **How to prove equivalence** | There is a parity fixture comparing judgments item by item across both paths, **including one normal operation that must allow** | Only running positive cases, only proving "it can run to completion" |

**The counter-criterion in one sentence**: "get it running first, wire up the gate later" = fancy backdoor.

---

## 12. Anti-patterns (three classes by layer; 81 in the full library, this package lists only representative items)

| Layer | Typical anti-pattern | Detection signal |
|---|---|---|
| **Premise layer** | Pseudo-reuse, over-engineering, missing version reconciliation, speaking with old-draft line numbers | Conclusion depends on "I remember" |
| **Process layer** | Ground truth unverified, grep counter-evidence missing, dispatch boundary unclear, toolchain concurrency conflict | Two rounds in and still fixing the same place |
| **Report layer** | Audit report itself invalid, monitoring across schedulers, numbers disconnected from conclusions | Report says "fixed" but no corresponding line in the body |

> Numbering range omitted: the full 81-item anti-pattern list is not in this package (redacted); here only one representative item per class is kept.
> When citing, write "three representative items", **do not write "see this package for the full 81"**—the package does not contain them.

The three most expensive:
1. **Directly accepting "the auditor says it is not implementable"** → first classify per Section 5; most are ruling gaps.
2. **Treating "three models agree" as a conclusion** → first check the model field; three copies from the same source = one.
3. **Using "recorded" in place of "fixed"** → written in the risk table ≠ risk closed.

## 13. Cost and Cadence

| Item | Magnitude | Basis |
|---|---|---|
| Single round, external three-model | 97–162 s, ¥0.12–0.21 | Upper-bound estimate, not a bill |
| Lightweight two-model, 3 rounds | approx. 5–10 min, cash ¥0 | Own compute |
| Typical rounds for one proposal | 2–3 rounds (marginal returns approach zero from round 4) | Empirical, varies with complexity |
| Delivery gate, single pass | ≈1 round | No report, no authorization (within ≤¥20 threshold) |

**Cadence discipline**: multi-round adversarial convergence (>3 rounds) requires a round budget declared upfront; the delivery gate pass is a default action—do not switch it off to "save cost."

---

**Chapter criterion**: a finding counts only when three things are all present—**traced to a line number, rewritable as a single action, verifiable after the fix**. Missing any one, it is still an "opinion," not an "issue."
