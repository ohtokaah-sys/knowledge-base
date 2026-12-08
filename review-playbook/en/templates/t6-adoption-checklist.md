# External Team Rollout Checklist · t6

> Reference number families: G (numbers appearing in this template may only belong to these families)

> Usage: fill in once at project kickoff, re-evaluate once at the end of each phase. **Usable without scoring**—the checkmarks themselves are the progress.

---

## 0. Starting-Point Self-Assessment (16 capabilities, 0/1/2/3)

0 = absent | 1 = paper tiger | 2 = someone does it | 3 = has an enforcer + records

| Capability | Score | Evidence (write file/command, not "yes") |
|---|---|---|
| Problem definition |  |  |
| Assumption table |  |  |
| Architecture slicing |  |  |
| Multi-angle lenses |  |  |
| Self-review |  |  |
| Parallel heterogeneous review |  |  |
| Internal tenth man |  |  |
| External multi-model audit |  |  |
| Three-way triage of findings |  |  |
| Convergence criteria |  |  |
| Evidence grading |  |  |
| Competing hypotheses |  |  |
| Mechanism gate |  |  |
| Replay calibration |  |  |
| Observation surface completeness |  |  |
| Postmortem and rollback |  |  |

**Total score <24 ⇒ still in the "relying on people being reliable" stage**; do not go straight to hooks.

---

## 1. Substrate Layer Selection

| Layer | Do you have it | Description |
|---|---|---|
| A Document level |  | Template + process + people |
| B CI level |  | Repository permissions + pipeline |
| C Host level |  | Platform that can intercept the execution process |

> Suggested starting point: A. If A doesn't run smoothly, B/C will only automate a broken process.

---

## 2. Phase Checkpoints

### Phase 0 (Week 2)

- [ ] Selected 1 real in-flight proposal (not an exercise)
- [ ] Assumption table ≥5 rows, each row has a third column
- [ ] Ran external heterogeneous review once
- [ ] At least 1 finding that "would change the conclusion"
- [ ] Baseline three-row table (rework rate / rounds / elapsed time)

**Fail**: external review has zero findings and all are wording ⇒ check material completeness and same-source issues.

### Phase 1 (Week 6)

- [ ] Findings register in use (≥10 real records)
- [ ] Each has one of four verdicts + supporting command
- [ ] Convergence criteria written down and executed once
- [ ] Both ledgers simultaneously zeroed once
- [ ] Sample 10 records, ≥8 can be given a verdict

### Phase 2 (Week 10)

- [ ] 3 rules pass G1–G5
- [ ] Criteria are pure functions, with unit tests
- [ ] Replay reports "triggers/day + mislabel rate"
- [ ] Has decision log and one-click off
- [ ] Uninstall drill has echo

### Phase 3 (Week 13)

- [ ] Coverage matrix has a "bare cells" list and schedule
- [ ] Monthly mislabel rate report has numbers
- [ ] Postmortem-bound rules ≥1
- [ ] A second person can independently run through Phase 1

---

## 3. Role Confirmation

| Role | Who (role name) | Concurrent | Conflict check |
|---|---|---|---|
| Review lead |  |  | Does not review own work |
| Independent reviewer |  |  | Not in the execution chain |
| Gate Owner |  |  | Not the blocked business side |

---

## 4. Three Red Lines (if any is unmet, do not proceed to the next phase)

- [ ] When any gate is turned off, someone knows within 24 hours
- [ ] 🔴 The reviewer of a change ≠ the executor
- [ ] Every "fixed" can attach an echo of old behavior→new behavior

---

## 5. Budget and Benefits (quarterly re-evaluation)

| Item | Planned | Actual |
|---|---|---|
| Person-days invested |  |  |
| External review cost |  |  |
| Rework rate change |  |  |
| True defect rate |  |  |
| False-block rate |  |  |
| Escape count |  |  |

**Continue/pause criteria**: at quarter end, rework rate has not decreased and true defect rate has not increased ⇒ pause layer expansion, first fix "whether the criteria are decidable."
