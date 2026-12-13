# 00 · Panorama: What Exactly This Capability Consists Of

> In one sentence: **Solution capability = forcing assumptions out before writing; review capability = forcing evidence out before believing; both share one substrate of "criteria + enforcer + record."**

---

## 1. Three Kinds of Failure, Three Kinds of Capability

The failure of any deliverable ultimately falls into one of three categories:

| Failure type | Question | Typical loss | Corresponding capability |
|---|---|---|---|
| **Wrong direction** | Are we solving the real problem? | Discover the premise doesn't hold only after finishing; everything is reworked | Solution design (01) |
| **Wrong implementation** | Is what the code does the same as what the solution says? | Tests green, production red; fixed then recurs | Code review (02/03) |
| **Wrong mechanism** | Is the mechanism we think is running actually running? | Zero alerts, zero interception, silent failure | Hooks and observation (06/08) |

The three failure types have an **amplifying relationship**: wrong direction → the harder you implement, the further off you go; wrong mechanism → nobody discovers the first two kinds of error. So in terms of rollout order, **the mechanism goes one step first**, but it is not the sole priority: wrong direction can at least still be caught by the mechanism, whereas with a wrong mechanism the first two kinds of error are never discovered by anyone; and when the direction is truly wrong, the mechanism can't save it either — **the two proceed in parallel, with the mechanism landing one layer first.**

> Note: "wrong judgment" in the matrix in Section 3 is a subclass of "wrong direction" (insufficient evidence leading to distorted directional judgment); it is listed separately only to correspond to Chapter 04, and is not a fourth category.

---

## 2. The Six-Layer Substrate

```mermaid
flowchart TB
  L0["L0 Charter and authority<br/>what is mandatory / what is forbidden / who approves"]
  L1["L1 Evidence discipline<br/>anchors · definitions · recency · graded wording"]
  L2["L2 Method library<br/>design / review / intelligence / security / experiments"]
  L3["L3 Review pipeline<br/>self-review → parallel → merge → fix all → re-review"]
  L4["L4 Execution-point hooks<br/>block · inject · account · annotate"]
  L5["L5 Observation and postmortem<br/>verdict log · mislabel rate · incident review"]
  L0 --> L1 --> L2 --> L3 --> L4 --> L5
  L5 -.->|replay calibration / criteria revision| L4
  L3 -.->|findings feed back| L2
```

| Layer | What it solves | Minimal form | What happens without it |
|---|---|---|---|
| L0 Charter | Authorization boundary, stop conditions, irreversible list | One page of "must do / forbidden / who approves" | Review becomes unauthorized nitpicking, or overreach proceeds |
| L1 Evidence discipline | Makes conclusions reviewable | Three items: paste the command, state the basis, state the recency | Numbers from memory; debate cannot converge |
| L2 Methodology library | Different tasks use different rulers | 5 slices (solution/code/intelligence/security/experiment) | One hammer for every nail |
| L3 Pipeline | Turns "finding problems" into a process | Five steps + three-way triage | Relies on individual heroes; quality fluctuates with the person |
| L4 Hooks | Gives rules an enforcer | 3 interception points **before action** (8 execution-point classes is the full form) | Rules written in documents, enforced by no one |
| L5 Observation | Knows whether the mechanism is alive | Decision log + monthly mislabel rate | "Already hardened" can never be falsified |

**Reference scale** (basis: a single-person + Agent environment that ran for about 8 months, measured 2026-12-07): 500+ method entries, 1800+ scripts, 40 interception plugins. But **the core criteria number fewer than 30, the hooks are only 8 classes, and the templates are only 6** — the long tail is scenario adaptation, not the capability itself. Don't let scale intimidate you.

---

## 3. Capability Matrix (16 Items)

| # | Capability | Failure solved | Trigger point | One-sentence criterion | Layer |
|---|---|---|---|---|---|
| 1 | Problem definition | Wrong direction | Before drafting | Is it fixing the symptom or the root cause — can you separate them in one sentence | L2 |
| 2 | Assumption table | Wrong direction | While drafting | Which number changes if it doesn't hold | L2 |
| 3 | Architecture slicing (TOGAF) | Wrong direction | Solution phase | Borrow the structure, not the nouns | L2 |
| 4 | Multi-angle lenses | Wrong direction | Solution phase | The same conclusion has been challenged by at least two lenses | L2 |
| 5 | Self-review | Wrong implementation | After writing | Checks form only (syntax/line count/checklist) | L3 |
| 6 | Parallel heterogeneous review | Wrong implementation | After writing | Reviewer and author are not from the same source | L3 |
| 7 | Internal tenth man | Wrong implementation | After writing | Questions assumptions node by node; looks at reasoning, not conclusions | L3 |
| 8 | External three-model audit | Wrong implementation | Before delivery | Mutually unaware; blind test reproducible | L3 |
| 9 | Three-way triage of findings | Wrong implementation | On receiving comments | Can you paste one line of command output | L3 |
| 10 | Convergence criterion | Wrong implementation | After fixing | 🔴 cleared + rest logged + no derivation across two rounds of the same family | L3 |
| 11 | Evidence grading | Wrong judgment | Collecting material | Source credibility × content credibility | L2 |
| 12 | Competing hypotheses (ACH) | Wrong judgment | Multiple explanations | The one refuted by the fewest inconsistent pieces of evidence | L2 |
| 13 | Mechanism gate | Wrong mechanism | Before action | Only when G1–G5 all pass does it qualify as a hard gate (five qualifications, a separate basis from the 8 execution-point classes) | L4+L5 (criteria execution + observational evidence) |
| 14 | Replay calibration | Wrong mechanism | Before go-live | N triggers/day + mislabel rate ≤10% | L5 |
| 15 | Observation surface completeness | Wrong mechanism | During operation | Zero parses must be judged 2, never 0 | L5 |
| 16 | Postmortem and rollback | Wrong mechanism | After incident | Timeline → multi-layer root cause → behavior pattern → fix list | L5 |

> This table can be used directly as a **self-assessment table**: score each item 0 (absent) / 1 (on paper) / 2 (someone does it) / 3 (has enforcer + record). A total <24 means you're still at the "relying on people being reliable" stage.

---

## 4. The Three Axioms

### Axiom One: Outsourced Enforcement
> If a rule is written only in prompts, documents, or meeting minutes, its enforcer is **the very person who might violate it**.

- Corollary: every "must" should be asked "who, at what point, using what criterion, intercepts or annotates."
- Counterexample: writing "run tests before committing" into the spec ⇒ nobody runs them. Writing it as a CI required check ⇒ someone runs them.
- Boundary: not all rules should be mechanized. Those that fail G1–G5 are downgraded to prompts/annotations; **forcing them into interceptions is worse than not having them** (the next time you're wrongly intercepted, the whole thing gets turned off).

### Axiom Two: Evidence Before Claims
> The strength of a conclusion must not exceed the strength of the evidence. An "unverified" that does not change any number you have written down should not appear in the plan.

- Corollary: every number carries its basis (measured/estimated/retracted); every status claim carries an anchor (command/echo/line number).
- Counterexample: "fixed," "live," "should be fine" — none of the three can be falsified.
- Boundary: evidence must also be graded. E3 (model self-report)/E4 (human relay) must not independently support a key conclusion; each must attach an E1 cross-hook (Chapter 07).

### Axiom Three: Convergence on a Stated Criterion
> "Zero findings" is structurally unreachable — minor defects have unlimited generative capacity. Chasing zero = infinite loop.

- Corollary: the convergence criterion is written as "🔴 cleared + 🟡🟢 registered + the same criterion family derives no new dimension for two consecutive rounds."
- Counterexample: still revising wording in round 5, yet claiming "not converged."
- Boundary: the criterion family itself must be frozen; changing it after freezing = opening a new round, not a breach.

---

## 5. Maturity Levels (for self-assessment)

| Level | Characteristics | Typical evidence | Next step |
|---|---|---|---|
| **Tier 1 · None** | Relies on personal experience; review = nodding | No records | Start with an assumption table + three-way triage |
| **Tier 2 · Paper** | Has standards, has templates, but no enforcement | Complete documentation, violations as usual | Rewrite the most painful item as a mechanical criterion |
| **Tier 3 · Someone Does It** | Key nodes are reviewed by someone; quality varies with the person | Review records exist, no statistics | Add "heterogeneous review" and "finding attribution" |
| **Tier 4 · Mechanism** | Hooks/CI block, decision logs exist | Can report mislabel rate | Replay calibration + net-benefit accounting |
| **Tier 5 · Self-calibrating** | Criteria are replayable, retirable, drillable | Uninstall drill records exist | Scale-up and cross-team replication |

> Notation note: the substrate uses layer names (L0–L5 are sequence numbers only); maturity uses five textual tiers — **maturity does not consume letter notation**; this is part of the notation budget.

Most teams are stuck at "paper → someone does it": not that they don't know review is needed, but that **they haven't turned "what to review" into criteria**.

---

## 6. Differences from Other Common Practices

| Common practice | What it solves | What it cannot solve | This handbook's remedy |
|---|---|---|---|
| Review meeting | Information sync, responsibility sharing | Structural problems masked by meeting cadence | Pre-meeting assumption table + post-meeting item-by-item rulings recorded in documents |
| Checklist | Omissions | New risks outside the list, rot of the list itself | Criterion family + quarterly checklist replay calibration |
| CI single point | Known defects | Design errors, semantic errors, silent failure | Plan review + exit gate + observation surface |
| "Have an expert take a look" | Local experience | The expert's same-source assumptions, unreproducible without records | Blind-test reproduction + external heterogeneous review |
| Multi-model voting | Reduces single-model bias | Three copies of same-source models treated as three-way verification | Check the model field first, then discuss consistency |

---

## 7. Measurement: Four Numbers Are Enough

| Metric | Definition | Target direction | Collection method |
|---|---|---|---|
| **Rework rate** | Proportion of rework after delivery due to "plan premises not holding" | ↓ | Project ledger |
| **True defect rate** | Proportion of "verifiable" findings among review findings | ↑ | Finding register |
| **False-block rate** | Proportion of gate blocks manually judged as false positives | ≤10% | Decision log sampling |
| **Escape count** | Defects found after launch that should have been caught by review | ↓ | Incident postmortem |

Do not use "number of findings" as a KPI — it rewards verbosity, not accuracy.

---

## 8. Before Reading the Next Chapter

Answer three questions first to decide your rollout order:

1. Your most expensive rework right now — is it **wrong direction** or **wrong implementation**? (Decides whether to read 01 first or 02/03)
2. Do you have an execution point that "can block before action"? (No → read the equivalent form in Chapter 06, Section 16 first)
3. The last time you said "fixed," what could you paste? (Cannot paste → first fill in the evidence grading of Chapter 07)

---

## 9. After Downgrading: What Guarantees Quality in Undecidable Domains

Downgrading "cannot be mechanically decided" to an annotation solves only half the problem — **what happens after the annotation is ignored?** This is the biggest vacuum in this methodology and must be filled.

| Layer | Applicable | Approach | Quality assurance |
|---|---|---|---|
| **Mechanical decision** | Deterministic criteria exist | Gate/script/replay | Mislabel rate ≤10%, retirable |
| **Structured human evaluation** | Rubric exists but human judgment needed | Two independent scorers → record disagreements → third person adjudicates | Sampling consistency (10–20 items, agreement rate ≥80%) |
| **Expert judgment** | No rubric (strategy/selection/risk appetite) | Write "judgment + rationale + what evidence would overturn it" | Conclusion wording downgraded two levels; reviewed quarterly |

Three disciplines:

1. **Downgrading must simultaneously downgrade conclusion strength**: the undecidable part must not be written as "confirmed," only as "very likely/possible."
2. **Two people independent, no scoring after discussion**: score separately first, then reconcile disagreements; scoring after discussion equals one person scoring twice.
3. **Expert judgment must leave falsification conditions**: if you cannot write "under what circumstances I am wrong," it is not a judgment, it is a position.

> Criterion: **Downgrading is not exemption.** Downgrading changes only "who decides," not "someone must decide."

---

**Chapter criterion**: If you remember only one sentence after reading — **rules without an enforcer are paper; conclusions without anchors are guesses; convergence without a criterion is an infinite loop.**
