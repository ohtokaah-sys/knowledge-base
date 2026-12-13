# 11 · Implementation Roadmap: From "Someone Reviews" to "There Is a Mechanism"

> Criterion: **Get the minimal closed loop running first, then talk about scaling.** Rolling out the full set at once = nobody uses it three months later.
> Another criterion: **Every stage must have verifiable evidence of benefit**, otherwise there is no budget for the next stage.

---

## 0. First Choose the Substrate Layer (Face the Cost Honestly)

| Layer | What is needed | What is gained | Typical investment |
|---|---|---|---|
| **A Document level** | Template + process conventions + people | Assumption table, three-way triage, convergence criteria | 1 person × 2 weeks to start |
| **B CI level** | Repository permissions + pipeline | Pre-action interception, decision logs, replay | 1 person × 4–6 weeks |
| **C Host level** | A platform that can intercept the execution process (agent runtime/gateway/scheduler) | Context injection, exit annotation, state hooks | 1–2 people × 2–3 months |

**Recommendation**: Do not start with C. If layer A does not run smoothly, layer C will only automate a bad process.

> The "six layers" described in Chapter 00 is the complete form. Most teams only need layers A + B to capture 80% of the benefit; layer C is for scenarios that need to "keep machine behavior under control."

---

## Stage 0: Pilot (2 Weeks)

**Goal**: Prove that "external heterogeneous review can find problems that self-review cannot."

| Action | Output | Acceptance |
|---|---|---|
| Pick 1 **real in-flight** proposal (do not fabricate an exercise) | Assumption table filled with 5–8 rows | Each row has "if invalid, which number changes" |
| Run one external review (model/team from a different source) | Review report | At least 1 finding that "would change the conclusion" |
| Record baseline: rework rate, review rounds, average time | A three-row table | Has numbers (even estimates, with the basis stated) |

**Failure signal**: External review yields zero findings and only wording suggestions ⇒ either the materials were incomplete, or the reviewer and the author share the same source.

---

## Stage 1: Minimal Closed Loop (4–6 Weeks)

**Goal**: Give "find problem → disposition → convergence" a fixed shape.

| Action | Criterion |
|---|---|
| Put the three-way triage of findings on the wall | Every finding can be classified as "verifiable / already neutralized / speculative" |
| Findings register | Each entry has: source, line number, verdict (one of four), supporting command |
| Write down the convergence criteria | 🔴 cleared + the rest registered + no derivatives for two rounds within the same family |
| Both ledgers (disposition table + to-do queue) reach zero simultaneously | Each posts a one-line echo |
| Trial-run the template 3 times | Each completion takes no more than 30 minutes |

**Acceptance**: Randomly sample 10 historical findings; 8 or more can be assigned one of the four verdicts with supporting evidence.

---

## Stage 2: Gating (6–8 Weeks)

**Goal**: Move the three most painful rules from paper to the execution point.

| Action | Criterion |
|---|---|
| Select 3 rules that pass G1–G5 | All pass; those that do not are downgraded to annotations |
| Write a pure-function criterion + unit test for each | The criterion can run independently, without depending on a plugin |
| Replay the last 30 days of real output | Report "N triggers/day + mislabel rate from a sample of 50" |
| Move to live once the admission line is met | Annotations ≤40/day, mislabels ≤10% |
| Decision logs + policy switch | Can be counted by day, can be turned off with one click |
| Uninstall drill | After switching off, return to baseline, with an echo |

**Acceptance**: After any gate is turned off, someone knows within 24 hours (alert or daily report). If this cannot be done ⇒ the gate is not considered live.

---

## Stage 3: Scaling (3–6 Months)

**Goal**: From "a few gates" to "coverage matrix + mislabel-rate governance + postmortem closed loop."

| Action | Criterion |
|---|---|
| Coverage matrix (failure category × whether a gate exists) | Every uncovered cell has an owner and a schedule |
| Monthly mislabel-rate report | Has numbers, has trends, has下线 decisions |
| Postmortem → bind to rules | Each recurrence produces "structural cause + mechanical rule + evidence" |
| Cross-team replication | A second team can independently run Stage 1 |
| Criteria replay library | New criteria must pass replay before going live |

---

## 1. Roles (Minimum 4, Can Be Concurrent)

| Role | Responsibility | Prohibited |
|---|---|---|
| **Review lead** | Set criteria, adjudicate disagreements, maintain the register | Cannot review proposals they wrote |
| **Implementer** | Draft, revise per rulings | Cannot issue "converged" to themselves |
| **Independent reviewer** | Maker-checker for 🔴 changes | Cannot be someone on the execution chain |
| **Gate Owner** | Criteria, replay, mislabel rate, retirement | Cannot simultaneously be the business side being blocked |

> Criterion: **executor ≠ judge**. The same person both running the card and adjudicating the card equals no review.

### 1.1 What If One Person Holds Multiple Roles (The Reality of Small Teams)

In teams of fewer than three people, the "independent reviewer" is usually the same person. In that case, do not pretend independence; choose one approach and **state the downgrade explicitly**:

| Approach | Method | Independence | Cost | Applicable |
|---|---|---|---|---|
| **Rotating review** | Cross-review within the same group: A writes, B reviews; B writes, A reviews | Weak (shared context) | Lowest | Routine changes |
| **External review** | Different team / model from a different source / external consultant | Medium | Medium (time + cost) | 🔴 changes, external delivery |
| **Asynchronous cold read** | Re-read your own work after 24h, looking only at the materials, not at memory | Weak | Lowest | Single-person emergency |

Three disciplines:
1. **The downgrade must be written on the deliverable**: write "rotating review" or "external single-point review," not "independently reviewed."
2. **Independence downgraded one level ⇒ 🔴 risk raised one level**, and register it under the same-category defects in Chapter 10.
3. **Resolve the interpersonal friction problem with three things: "criteria aimed at the work + written rulings + no blame"**: verdicts attach to criteria, not people; rulings go into the register; postmortems do not assign blame.

> Criterion: When you cannot achieve "different people," at least achieve "different time points, different materials, and conclusions that state their uncertainty."

---

## 2. Cost (Budgetable Magnitudes)

| Item | Magnitude | Notes |
|---|---|---|
| Stage 0 | 2–3 person-days | Mainly selecting materials and understanding the template |
| Stage 1 | 5–8 person-days | The register and verdicts require one training session |
| Stage 2 | 10–15 person-days | Pure-function criteria + replayer are the bulk |
| One round of external three-model review | Minutes, cost <¥1 | Estimated at 2026 public prices, not a bill |
| Monthly maintenance per gate | 0.5 person-days | Replay + mislabel sampling |

**Two things not to skimp on**: the replayer (without it you cannot prove the gates work) and the independent reviewer (without it you cannot handle 🔴).

---

## 3. Metrics (four numbers, reviewed quarterly)

| Metric | Definition | Target |
|---|---|---|
| Rework rate | Proportion of rework after delivery due to invalid premises | ↓ by 30% or more |
| True defect rate | Share of findings that are "verifiable" | ↑ to 40% or more |
| False-block rate | Proportion of blocks judged to be false positives | ≤10% |
| Escape count | Defects found after launch that should have been caught | ↓ |

**Do not** use "number of findings" as a KPI—it rewards verbosity.

---

### 3.1 Governance budget (guarding against "methodology self-cannibalization")

The more refined the governance, the more easily it is understood only by the governors themselves—spending enormous effort governing governance itself, so that the output shifts from "fewer incidents" to "more reports." Four budgets hold this curve down:

| Budget | Rule | What to do when breached |
|---|---|---|
| **Notation budget** | Letter notation families ≤5 sets; adding a new one requires deleting an old one | Merge/delete first, then discuss new notation |
| **Criteria budget** | Two consecutive quarters of "new criteria added > criteria retired" | Stop adding; first replay and retire those with zero triggers |
| **Time budget** | Governance-related investment ≤20% of total work hours | Cut inspection items; add no new gates |
| **Report budget** | New fields in alerts/daily reports ≤1 per month | New fields must replace old fields |

**Self-cannibalization criterion**: if a quarter's gate work mainly produces "new documents, new notation, new checklists" rather than "escape count down, false-block rate down," self-cannibalization is already underway. The correct action at this point is to **retire**, not to iterate.

## 4. Eight common failure modes

| # | Failure mode | Symptom | Countermeasure |
|---|---|---|---|
| 1 | **Buying tools first** | A static scan/review platform is deployed, but the process is unchanged | Define criteria first, then choose tools |
| 2 | **Rolling out the full set at once** | All six layers laid down simultaneously; three months later nobody uses them | Phases 0/1 do only three things |
| 3 | **No independent review** | 🔴 judged "no problem" by the executor themselves | Maker-checker; if absent, escalate |
| 4 | **Appraising by finding count** | Reviewers start padding their counts | Switch to appraising "true defect rate" |
| 5 | **Gates without replay** | False blocks on launch; switched off a week later | Replay calibration + admission line |
| 6 | **Shadow period as a calendar** | "Wait 30 days and see," while violations continue as before | Substitute historical replay |
| 7 | **Auditors from the same source** | Three sessions on the same model, conclusions highly consistent | Check the model field first |
| 8 | **Changing documents but not mechanisms** | Postmortem written, same problem recurs next month | Bind to rules + mechanical evidence |

---

## 5. Minimum viable set (if you can only do three things)

1. **Assumption table** (third column mandatory);
2. **External heterogeneous review** (change the source; give only the material, not the conclusion);
3. **Three-way triage of findings** (act only on the verifiable).

None of the three requires platform changes; results are visible in two weeks.

---

## 6. 90-day checkpoints

| Time | Check | Pass criterion |
|---|---|---|
| Week 2 | Pilot postmortem | At least 1 finding that changes a conclusion |
| Week 6 | Closed-loop check | 8 of 10 sampled items can be phrased as criteria |
| Week 10 | Gate check | 3 gates have replay data + mislabel rate |
| Week 13 | Scale-up preparation | Coverage matrix has a list of uncovered cells + schedule |

**If any checkpoint fails, stop and fix the mechanism; do not add the next layer.** This is the most important rule in the entire roadmap: **the substrate is grown, not laid down.**

---

## 7. Three sentences for external teams

1. **Copy the criteria first, not the tools.** Tools change faster than criteria.
2. **Control the "irreversible" first, then the "non-standard."** The former hurts after a single occurrence; the latter can wait.
3. **Every gate must be switchable off, and when it is switched off, someone must know.** If you cannot do this, do not go live.

---

**Criterion for this chapter**: the sign of successful implementation is not "how many gates there are," but **"a newcomer who does not follow the practice gets blocked."** Anything that relies on self-discipline is not a mechanism.
