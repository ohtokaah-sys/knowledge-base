# 01 · Solution Design: Force the Assumptions Out, Then Start Building

> Core criterion: **Any "unverified" item that does not change a number you have written down should not appear in the solution—either compute it in tiers or carve it out as an independent exposure. Trading annotations for liability disclaimers is the sole entry point for this class of defect.**

Solution design capability is not about "writing beautifully"—it is about **putting on the table, before the first line is written, the things that would overturn the conclusion**. This chapter is organized in three stages—"before drafting → during drafting → after drafting"—and closes with how to use TOGAF and 15 lenses.

---

## 1. Five Gates Plus One Meta-Gate Before Drafting

These five items are not for use during audit; they are **part of the drafting action itself**. By the time you audit, it is already too late: you will be circling around errors you created yourself.

| Gate | Question | Common Failure Mode | Mechanizable? |
|---|---|---|---|
| **Gate 1: Conclusion strength = evidence strength** | Search the full text for "unverified/expected/should," and ask item by item: would a bad result change the numbers? | Using "to be confirmed" as a liability disclaimer while the conclusion stays written in stone | Yes (grep + human judgment) |
| **Gate 2: One rule ≠ one product** | List all billable items on the page; for quotas ask four things: account/region/which application/validity period | Deriving overall capacity or price from a "single rule" | Partial |
| **Gate 3: Three-tier time criteria** | First time / silent for 30 minutes / overnight 8 hours—write the system behavior for each, and run reverse tests | Treating a successful `ping` as proof the long connection is alive | Yes (fixtures) |
| **Gate 4: Three-piece set for pending items** | For each pending item write: trigger condition / latest decision point / default action if undecided | Listing only the questions without giving default values | Yes (structural check) |
| **Gate 5: Three non-construction scenarios** | Phone down / on the move / midnight emergency—write the system behavior for each | Writing only the "happy path" | Only via humans or heterogeneous models |
| **Meta-gate: Anti-pattern library** | Grep past anti-patterns before drafting; do not write from memory | Stepping on the same pit repeatedly | Yes (word list) |

> 1/2/3 can be mechanically detected; 4/5 can only rely on humans or multiple models. **The shortfall of self-review is not the degree of care—it is the same pair of eyes and the same set of assumptions**—this is why Gate 5 requires an external perspective.

**When reviewing a "general specification/methodology" rather than a concrete solution, switch rulers** (six questions):
① Is the material complete (are attachments truncated)? ② Do the tool assumptions hold in this environment? ③ Is the evidence grading tied to the tool or to the claim? ④ Is there a coverage and blind-spot list? ⑤ Is there a time anchor (commit/version)? ⑥ Do absolute prohibitions have an exemption path?
Criterion in one sentence: **A solution review asks "is this decision right"; a specification review asks "can this rule be executed in this environment"—a rule that is inevitably violated in this environment is not a rule, it is a paper tiger.**

---

## 2. Solution Skeleton: The Four-Piece Set, Present at Drafting Time

A solution is written for "people who did not participate in drafting" and is meant to be executed. Retrofitting after the fact usually does not work, because every conclusion must be re-verified.

### 2.1 Assumption Table (Four Columns; Missing One Column Means It Is Not an Assumption)

| Assumption | Basis Type | Which Number/Conclusion Changes If It Fails | When It Can Be Closed by Measurement |
|---|---|---|---|
| Example: single-instance memory ceiling 4 GB | Source code read | Instance count ceiling drops from 12 to 6 | One probe stress test |
| Example: peer supports long connections | Vendor documentation (secondhand) | Real-time push solution is void; fall back to polling | First day of integration |

- The third column is the **closure anchor**: an assumption you cannot write out means it does not affect the conclusion and should not take up space.
- The fourth column prevents "permanent suspension": a field existing in source code ≠ it has a value every round in the live system; the latter can only be closed by a probe.
- Only four basis types are allowed: **source code read / measured / estimated / relayed**. Anything marked "estimated" must give a range.

### 2.2 Delivery Self-Verification Section

Artifact path + measured line count/bytes + one verification command that runs in 30 seconds + a "numbers and definitions" table.
**Any claim of "written to disk/verified" must be accompanied by output**; if you cannot paste it, write "unverified."

### 2.3 Items Awaiting Decision (TBD-1..TBD-n; avoid the fix priorities P0–P2 from Chapter 08)

Any decision that **changes boundaries**—coverage scope, block versus annotate, which categories to open first, billing unit—should be listed centrally, each with a "recommended default + one-sentence rationale."
- Listing only questions without recommendations = pushing design work back to the superior.
- Making definition changes as self-decided = overstepping authority.
- Mnemonic: **change implementation = self-decide; change definitions = must ask; delete things = must ask; add audible output = self-decide.**

### 2.4 Review Guide

Provide two versions: a 30-second version (listing only the 3 must-read sections) and a full version (one-sentence key point per section), and state clearly which sections can be skipped.
Without this section, long documents cause reviewers (including external models) to spend their budget on appendices.

> Additional discipline: in the body text, always write **role names** for executors, never "I." Otherwise external models will read "I" as the user and produce false must-fix items like "the user must first confirm."

---

## 3. Problem Definition: Distinguish Symptom from Root Cause First

Before fixing anything, answer four questions:

1. **What is the real problem?** Write the symptom (phenomenon) and the root cause (mechanism) on two separate lines.
2. **Where is the boundary?** What is in scope this time, what is explicitly out of scope, and what depends on others?
3. **What is the single core?** If you could change only one place, which change yields the greatest benefit?
4. **How do you falsify it?** What observation result would prove "this solution is ineffective"? If you cannot write it, there is no acceptance.

### 3.1 Three-State Comparison (Before Deciding)

For each candidate solution, write three columns:

| Dimension | Status Quo (No Change) | Solution A | Solution B |
|---|---|---|---|
| Cost | | | |
| Worst case | | | |
| Exit cost | | | |
| Disruption to existing process | | | |

**A comparison without a "status quo" column is a pseudo-comparison**—it implicitly sets the cost of "doing nothing" to zero.

### 3.2 Change Classification

| Level | Criterion | Approval |
|---|---|---|
| Implementation level | Does not change definitions, does not change boundaries, reversible | Self-decide, report |
| Definition level | Changes red/green semantics, changes thresholds, changes criteria | Must ask |
| Irreversible level | Deletes data, publishes externally, swaps credentials | Independent authorization + rollback drill |

### 3.3 Cross-Cutting Concerns Up Front

Security, observability, cost, compliance, internationalization—**these are not wrap-up items**. Each cross-cutting item must have a section in the solution, even if the conclusion is "not involved this time, reason being X."

---

## 4. TOGAF: Borrow the Structure, Not the Nouns

The value of TOGAF 10 is not in the eight phase names of the ADM, but in **forcing you to think in the order "principles → architecture → opportunities → solutions → migration → governance."** Applying the full ADM directly is too heavy for most teams; the correct usage is **slicing**.

### 4.1 The 28 Principles (Four Groups + Meta-Principles)

| Group | No. | Principle | In One Sentence |
|---|---|---|---|
| **A Definition** (7) | M1 | Change orientation | Before producing anything, ask what change it is meant to drive; do not produce documents for the sake of documents |
| | M2 | Three-state comparison | First write out [baseline], [target], [transition state]; the gap items = the work list |
| | M3 | Problem definition and single core | Filter out the single core that is "most critical + intervenable + one move affects the whole body," and write "why not the others" |
| | M4 | Three-way information split and gap pricing | Conclusions are split into columns [known facts] [key assumptions] [to be verified]; each gap gets the fastest verification path |
| | M5 | Stakeholder mapping and seven-part conclusion | Who reads it / what they care about / what form / when to deliver; conclusion = conclusion → basis → alternatives → trade-offs → decision → impact → verification |
| | M6 | Four-dimensional scoping | Coverage breadth, refinement depth, time span, uncertainty—these determine how far is far enough |
| | M19 | Scenario—role—expected outcome | Write it as "who, in what environment, does what, and what success looks like"; criteria are SMART |
| **B Design** (6) | M7 | Partitioning and layering | Split large problems into partitions first, then layer them, process block by block and assign ownership |
| | M8 | Domain decomposition and closed loop | Decompose into domains with single responsibilities (domain-role-task-measurement), and draw the feedback reinjection path |
| | M10 | Building blocks and asset reuse | Decompose into standardized building blocks; search existing assets first rather than building from scratch |
| | M12 | Capability vs. value stream dichotomy | Distinguish "what to do" (capability, stable) from "how to deliver value" (value stream, end-to-end) |
| | M13 | Trade-off matrix and criteria first | Define criteria first → compare item by item → give recommendations and state what was sacrificed and what alternatives were retained |
| | M20 | Three-view artifacts and metamodel checklist | Organize information in three views: catalog/matrix/diagram; use the metamodel as a completeness checklist |
| **C Execution** (5) | M9 | Iteration and minimum viable architecture | Minimum unit → success threshold → verification → replicate and scale; verification is an independent phase |
| | M11 | Three-way capability ownership and platform-level criteria | Centralized build / local execution / external partner; before consolidating, ask "will this still work in another scenario?" |
| | M14 | Incremental attribution (four checks for false increments) | Rule out: carried by the overall market / moved over / double-counted / eating your own stock |
| | M22 | Tiered change response | Minor change / incremental / refactor tiers; when self-assessment is low, default to upgrading one tier |
| | M23 | Cross-cutting concerns upfront | Security/compliance/risk are incorporated at the start, not remediated afterward |
| **D Governance** (7) | M15 | Three-part risk structure and residual risk | Three columns: prevention/monitoring/response + residual grade before and after mitigation + review during execution |
| | M16 | Tiered readiness assessment | If basic items are not met, do not do advanced items |
| | M17 | Honest compliance grading | Fully compliant / compliant / not applicable / non-compliant; prefer downgrading |
| | M18 | Requirements traceability and version status | Requirements are traceable; 0.1 draft / 1.0 approved; approved ≠ final |
| | M21 | Contractual handover and gates | Set contracts at handover points, set review gates at key nodes, and explicitly exempt deviations |
| | M24 | Nouns are information concepts | Derive information concepts backward from key nouns, solidify them into a glossary, check for duplicates before creating cards |
| | M25 | Single owner and decision cadence | One decision-maker per category of matter (two A's is a defect); decisions are layered into forums |
| **Meta-Principles** (3) | M26 | Tailoring over copying | Tailor to context, but retain the core concepts |
| | M27 | Borrow structure, not labels | When transferring to another domain, the object must be redefined; borrow structure, not nouns |
| | M28 | Principles must carry costs | Four-part form: name/statement/rationale/implications—the "implications" column must state the cost; no cost column means no boundary |

> Usage discipline: **take only 3–5 principles per plan** and write them into the "design constraints" section; do not cite the rest. Cite all = constrain nothing.

### 4.2 Five-Step Slicing

| Step | Question | Output | Corresponding ADM |
|---|---|---|---|
| 1 | Which business capability/value stream does this support? | One cell on the capability map | Phases A/B |
| 2 | What is the gap between current state and target? | Gap list (including the cost of not changing) | Phases B/E |
| 3 | What candidate paths exist? What principles does each depend on? | 2–3 paths + trade-off matrix | Phases C/D |
| 4 | How to slice the migration? What to move first, where are the rollback points? | Migration batches + rollback plan | Phases E/F |
| 5 | Who checks at what point that it has not drifted? | Governance points (reviews/gates/metrics) | Phases G/H |

**Common misuse**: treating TOGAF as a document template, producing a 200-page architecture document that nobody uses. Criterion: **if you delete all TOGAF terminology from the document and the conclusions still hold, you used it correctly; if the conclusions depend on the terminology, you are performing.**

---

## 5. Layered Plan: L1 One Page, L2 Split by Domain

| Layer | Content | Length | Reader |
|---|---|---|---|
| **L1 Master plan** | Goals / what not to do / success criteria / milestones / risks | 1 page | Decision-makers |
| **L2 By domain** | Per domain: current state, target, tasks, dependencies, acceptance | 1–2 pages each | Executors |
| **L3 Tasks** | Executable work orders (including inputs/outputs/criteria) | Cards | The people doing the work |

Criterion: **every task in L1 must have a corresponding card in L3; if not found = the plan is wishful thinking.**

---

## 6. Multi-Angle Lenses: Every Conclusion Is Challenged by at Least Two Lenses

A single perspective inevitably has blind spots. A lens is not "saying the same thing in different words to praise it again"; it is **using different question structures to force out different conclusions**.

### 6.1 15 Lenses

| # | Lens | Core Question |
|---|---|---|
| ① | Function | What capability can I learn from this? |
| ② | Power | Who is using this as a weapon? Against whom? Protecting whom? |
| ③ | Cognition | How does it persuade people? |
| ④ | Critique | What is fake/hidden/distorted? |
| ⑤ | Action | What can I directly take and use? |
| ⑥ | Time | Why this point in time? What is the cadence? |
| ⑦ | Economics | What is the resource logic behind it? |
| ⑧ | Space | What is placed at the center? What is marginalized? |
| ⑨ | Architecture | What is the logic behind technology choices and system design? |
| ⑩ | Execution | Can commitments be verified? Are estimates grounded? |
| ⑪ | Attribution | Whose credit is the outcome? Can it be reproduced? |
| ⑫ | Delivery | Is there a gap between deliverables and requirements? |
| ⑬ | Statistics | Do the data collection and analysis methods hold up to scrutiny? |
| ⑭ | Role | Are the designer and the user seeing the same thing? |
| ⑮ | Rhetoric | For this audience, how should the story be told? (Output lens, use last) |

### 6.2 Selection Matrix (Don't Use Them All)

| Material type | Required | Suggested |
|---|---|---|
| Proposal document | Function + Critique | Power + Action |
| Technical material | Architecture + Critique | Function + Execution |
| Data report | Statistics + Critique | Function + Action |
| Project report | Execution + Action | Function + Critique |
| Acceptance report | Delivery + Critique | Execution + Action |

**Criterion**: Only run a "cross-comparison" when there are ≥3 lenses—the places where the same fact yields conflicting conclusions under different lenses are exactly where you should dig deepest. Using only 1 lens = single-angle analysis with a new title.

---

## 7. Post-Draft Self-Check (30 seconds)

- [ ] Every number carries its basis (measured/estimated/retracted)
- [ ] Every "unverified" item can answer "which number changes if the result is bad"
- [ ] Every pending item has a default action
- [ ] Each of the three non-build scenarios has been written once
- [ ] Executors are written as role names, not "I"
- [ ] The review guide has a 30-second version
- [ ] External materials cited are tagged with evidence grade and recency

---

## 8. Common Anti-Patterns

| Anti-pattern | Why it's bad | Alternative |
|---|---|---|
| Using "to be confirmed" to buy immunity | Conclusions are still written as fixed; risk hasn't shifted | Compute by tier, or list as a separate exposure |
| Applying TOGAF/frameworks wholesale | Terminology performance; readers can't grasp the conclusion | 3–5 principles + five-step slicing |
| Only a proposal with no current-state column | Pseudo-comparison; ignores the cost of "not doing it" | Three-state comparison |
| Treating basis changes as implementation details | Unauthorized change to red/green semantics | Change classification |
| Assumption table only says "confirmed" | No third column = as good as not written | Mandatory "which number changes if it doesn't hold" |
| Review comments scattered across conversations | Re-raised next round | Adjudicate item by item into the document body |

---

**Criterion for this chapter**: The quality of a proposal doesn't depend on how complete it is, but on **how easily it can be falsified**. A proposal that clearly states "under what circumstances I am wrong" is more reliable than an all-encompassing one.
