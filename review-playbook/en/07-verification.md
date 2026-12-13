# 07 · Verification and Experiments: Proving "the Mechanism Actually Works"

> Core proposition: **The value of a fixture lies not in "how many assertions it has," but in "whether it turns red when the mechanism fails."**
> All-green is the most dangerous state—it could mean there really is no problem, or it could mean the fixture never verified anything at all.

---

## 1. Two Orthogonal Dimensions: How It's Judged × Who Produces the Evidence

Compressing "who executes the judgment action" and "who produces the data supporting the conclusion" into a single code produces collisions where "J1 mechanical measurement" and "J1 mechanical judgment" share a label but mean different things. So split into two axes.

| Axis | Scale | Meaning |
|---|---|---|
| **Judgment layer J** | J1 mechanical / J2 semi-mechanical / J3 manual | Who executes the judgment action, and how automated it is |
| **Evidence source E** | E1 script measurement / E2 recomputable intermediate artifact / E3 LLM self-report / E4 human relay | Who produced the data supporting the conclusion |

**Notation format**: `J1·E1`.

**Three hard rules**:
1. 🔴 Critical-path conclusions **must not be supported solely by E3/E4**; E3 must carry an E1 cross-check hook (e.g., model claims it wrote to disk → verify mtime with `stat`).
2. J3 manual judgment must also carry an E label: a human reading script output = `J3·E1`; a human listening to a model's report = `J3·E3`. **These are not the same thing.**
3. When names collide, new dimensions get new letters; existing conventions are not touched.

> This rule is the mechanical antidote to "self-assessment treated as proven": **the same sentence, with a different E label, differs in credibility by an order of magnitude.**

---

## 2. Two Gates Against Fake Testing

| Gate | Requirement | Consequence of skipping |
|---|---|---|
| **① baseline** | Run the **measured baseline** first (old implementation / current state), record return values and timing | You don't know "what it looked like before the change," so you can't tell whether the fix actually did anything |
| **② oracle decidable** | Pass criteria must be objectively decidable; subjective items are handled separately | "Looks normal" becomes the only criterion |
| **③ refusal log** | Items "not done" are recorded by category, not conflated with "done wrong" | Coverage is inflated |

Criterion: **a comparison without a baseline is not a comparison**; a test without an oracle is not a test, it's a demo.

---

## 3. Risk Grading: CIA + Business Continuity + Compliance

| Level | Determination | Testing requirement |
|---|---|---|
| 🔴 High | Affects core availability / core data / production continuity / credential leakage / introduces a known CVE / compliance violation | Full plan + **independent reviewer** (maker-checker, not the executor themselves) |
| 🟡 Medium | Affects non-core data / some functionality | Full plan (may be iterative) |
| 🟢 Low | Affects only temp files / test data | Lightweight (pre-check + smoke + monitoring) |

**No independent review ⇒ risk goes up one level**; you may not label it "low risk" to slip it through.

---

## 4. Reversibility: A Continuum, Not Binary

Second-scale rollback / minute-scale / hour-scale / day-scale / irreversible—**recovery time and cost must be factored into the risk level**. "Technically rollbackable but requires 48 hours of manual rebuild" ≠ "one-click rollback."

**Standard checklist (any unchecked item ⇒ treat as irreversible)**:
- [ ] Downstream callback configuration
- [ ] Scheduled task trigger rules
- [ ] Third-party service dependencies
- [ ] Cache synchronization logic
- [ ] Data backup status
- [ ] Rollback script availability

**Criterion**: recovery time > the tolerance window of the change's expected benefit ⇒ treat as irreversible.

---

## 5. Test Depth Routing Table

| Change type | Judgment layer | Method |
|---|---|---|
| Code modification | J1+J2 | Syntax + unit + functional; add cross-dependency for shared components |
| Batch operations | J1+J2 | **Single sample first** + split into small steps (rollback threshold per step) + integrity |
| Experiment / control | J1–J3 | Pilot first + full run + statistics |
| Plan / design | J3 | Acceptance criteria + counterexample challenge + audit trail |
| Scheduled tasks | J1+J2 | Pre-check + first run + formulated observation window |
| Data / DB | J1+J2 | Backup → rollback plan → dry-run → execute → **actual restore verification** |
| Config change | J1+J3 | Read-back + hot-reload preferred + effect verification |
| Deletion / permissions | J1–J3 | Double confirmation + soft-delete preferred + least-privilege diff |
| Dependency upgrade | J1+J2 | Lockfile + checksum + vulnerability scan + rollback + data migration coverage |

**Observation window formula**: `≥ max(72h, 2× minimum scheduling period, one full business cycle)`. For annual / ultra-long-cycle tasks, substitute virtual time / simulation—**hard-waiting a full cycle = the clause is unenforceable = the executor will inevitably bypass it**.

---

## 6. Negative Proof: Death Experiments

All 🔴 critical paths + J1 high-risk tests must undergo a **death experiment** (deliberately inject an error, confirm the mechanism turns red); the executor may not downgrade this on their own authority.

**When the environment cannot support a mutation control** (e.g., the subject under test can read the production original directly, so deleting the copy has no effect):
- Honestly mark "death experiment not executable on this machine" and suspend it;
- **You may not substitute a positive all-green for it.**

> "Positive all-green" proves "it isn't broken when things are normal," not "it can be detected when it breaks." The latter is the substance of review capability.

---

## 7. Failure Paths and Rollback

The test plan must state:
1. What state the system is in after failure;
2. When rollback is triggered (a criterion, not a feeling);
3. How to roll back (command level);
4. How to verify recovery (echo-back).

**Rollback steps must have been rehearsed in advance** before they can be written into the plan—rehearse on a temporary copy / snapshot, not on the production path.

---

## 8. Making Boundaries Explicit

Write clearly "what is tested" and "**what is not tested**." Excluded items must include an impact rating: worst consequence / probability / whether acceptable.

Criterion: **a plan with no exclusions = a claim of full coverage**, and full coverage is impossible under a finite budget.

---

## 9. Fixture Design: Eight Groups of Anti-Patterns

### 9.1 Core Proposition and the Self-Proof Ceiling

When the fixture and the criteria come from the same person, they share the same misunderstanding—**a fixture can only prove "it acted as designed."** To prove the criteria themselves are correct, there must be an independent chain that **does not import the implementation under test** and drives the real entry point inside a sandbox.

### 9.2 Changing One Criterion = Changing Three Surfaces

A single judgment is typically read once each by the fixture, the probe script, the status page, and the inspection summary. Change only the fixture ⇒ the fixture goes green, the status page goes red every day from the next round on, and attribution looks like a new defect.

Fixed action: before changing, run `grep -rln '<criteria keyword>'` to list all consumers, change the whole batch together, and at closeout run each exit script and paste its rc. **A green exit script is also a deliverable.**

### 9.3 Dual enforcers: three-arm acceptance

When the same criterion has a second enforcer (narrowing A to align with B), you must run A and B each once on **the same real input**, and assert the same verdict and the same rc.

| Arm | Input | Expectation |
|---|---|---|
| ① Real production sample | The same real input | Both judge the same, neither blocks, paste rc for each |
| ② Counter-sample | Genuinely missing the target section | Must FAIL—proves the narrowing did not turn the criterion into a constant PASS |
| ③ Full-suite regression | All cases | Per-case rc sequence |

⚠️ "Zero parses ⇒ SKIPPED(rc=2)" is a legitimate and correct result; do not loosen it to PASS just to make the report look good. **Only both SKIPPED + both rc=2 counts as the same standard.**

### 9.4 When red, don't change the product first

Call the **criterion function under test directly** in-process on the same input and read the real return value—a fixture that omits an expected parameter will read a correct implementation as broken.

Observed form: the suite reports "should have blocked but let through," while a direct call to the criterion returns block for the same input; the cause of red is that the fixture case did not pass `expect_block=True` (default expectation = allow) ⇒ **what is red is the fixture's own expected value**.

Fixed order: direct call to get the true value → compare with expectation → only if the true value is also reversed do you touch the product, and the direction may only be harder.

### 9.5 Two kinds of red: assertion-type vs crash-type

| Type | Form | Handling |
|---|---|---|
| **Assertion-type red** | `FAIL:` with expected/actual | Attribute per 9.4 |
| **Crash-type red** | `E` line / Traceback | **Fix the fixture first, don't touch the product** |

Typical crash: the metric function returns `None` when the sample count is 0, and the fixture formats it with `{x:.0%}` ⇒ `TypeError`, the whole fixture exits at the printing stage, and it reads like "the mechanism failed."

After fixing, **run that fixture alone first** until "0 failures," then rerun the full set—cases after the crash point were never reached in the same run.

### 9.6 Calendar drift

"Pinned absolute entity + relative window" = a time bomb. The fixture pins "a session on a certain year, month, day," and the query window is "the last 30 days" ⇒ on some day it will inevitably turn red, while not a single record is missing from the store.

The failure message must carry `window=N pinned=<ts> age=M`, otherwise the next person will start investigating from "the data was lost."

### 9.7 Wrong criterion, reversed conclusion

Before writing down any criterion, ask: **"Would this number also turn out this way when the target phenomenon 'does not happen'?" If yes ⇒ the criterion is invalid.**

Examples:
- To test "whether two objects have merged," count **the number of objects after merging**, not the number of separator markers—after merging into one, the marker count does not change anyway, and using it as a criterion reads "already merged" as "not merged."
- To test "whether it has improved," you must retest on **the same set**; two readings with different sample sizes cannot be placed side by side as a Δ.

Landing point: when writing down a criterion, write "which batch of objects the numerator and denominator each count" on the same line.

### 9.8 "Which to choose" fixtures must create a divergence

Sorting / generation selection / priority / default value / finding the first satisfying candidate—the fixture must create an input where **two criteria give different answers**.

Creating only one candidate, or letting the old and new standards happen to select the same object ⇒ old and new implementations are both green, and not a single thing was verified.

Standard form: candidate A (the old standard would select it, but it does not satisfy the subsequent precondition) + candidate B (the new standard should select it, and it is indeed usable), assert that B is selected; and write "the old standard would select A" into a comment or a control assertion. **The value of the fixture lies precisely in this divergence.**

### 9.9 Negative controls must clear state first

For controls like "no credential should be rejected," you must first clear the test client's credential state—the in-process client carries its own cookie jar and will automatically carry the session from the previous login step into the next step, so the control request returns 200, and on site it reads like an auth hole.

---

## 10. Independent verdict chain: proving the criterion itself is right

| Layer | What it does | What it does not count as |
|---|---|---|
| 1 | Fixture (unit level) | Only proves it acts as designed |
| 2 | Sandbox driving the real entry point (without importing the implementation under test) | Only proves the entry point is reachable |
| 3 | Negative control (constructing input that must fail) | Only proves it will turn red |
| 4 | External heterogeneous review (another source reads the artifact) | Only proves others see it the same way |

Only with all four layers is it called "the criterion is trustworthy." Most teams have only layer 1, so "all green" becomes a kind of faith.

---

## 11. Controlled experiment: four stages

| Stage | Purpose | Criterion |
|---|---|---|
| **Pilot** | Verify the task and fixture are feasible | Single sample runs through, output format stable |
| **Format calibration** | Eliminate false differences caused by format differences | Repeat the same input N times, variance acceptable |
| **Batch** | Collect the main data | Pre-registered sample size; do not change criteria midway |
| **Statistics** | Draw conclusions | Effect size + confidence interval; report negative results |

### 11.1 Three disciplines

1. **Criteria before experiment**: the rubric / scoring standard is frozen before the run starts and not changed after. Changed = a new experiment.
2. **n=1 does not extrapolate**: a single case's failure shows "this kind of failure exists," not the failure rate.
3. **Report negative results as they are**: a non-significant difference is written as "no difference observed," not as "trending upward."

### 11.2 Phantom fix: claiming a fix without fixing

| Form | Detection |
|---|---|
| Code unchanged, only comments/docs changed | `git diff` to see the actual changed lines |
| Changed, but not on the execution path | Trace the call chain from the entry point, confirm the hit |
| Path changed, but the service loads old code | Restart/reload verification + version endpoint |
| The criterion eats cache, input changed but not re-judged | Compare whether the fingerprint includes all inputs |

**Criterion**: **"Fixed" must be able to paste an execution echo of "old behavior becomes new behavior,"** otherwise it is only "changed."

---

## 12. Numerical ground verification

Every number in the report is checked against its original location, **without reading the whole paragraph**:

```bash
grep -n '<keyword>' <file> | head -5
sed -n '<L>p' <file> | cut -c1-160
```

Three reasons:
1. Model paraphrase amplifies ("may" → "will");
2. Secondhand summaries merge numbers of different standards into one;
3. Line numbers drift (they change with a revision), so they must be looked up fresh.

Criterion: **When citing someone else's numbers, you must be able to point to the line; if you cannot point to it, mark it "not retested."**

---

## 13. Pre-delivery verification checklist

- [ ] Every conclusion has a `J?·E?` annotation
- [ ] 🔴 Conclusions do not rest on E3/E4 alone
- [ ] Baseline has been measured
- [ ] Death experiment exists (or is honestly marked as not executable)
- [ ] Rollback steps have been rehearsed
- [ ] Exclusions carry an impact rating
- [ ] Fixtures turn red when the mechanism fails (at least one negative control)
- [ ] When criteria change, all three surfaces (fixtures / exit / baseline) are changed
- [ ] Numbers can be traced to the line

---

**Chapter criterion**: The quality of verification is not judged by "how many items were tested" but by **"the one time the mechanism broke, did it turn red?"** If you cannot answer that, all-green is just decoration.
