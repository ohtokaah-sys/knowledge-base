# 04 · Intelligence and Evidence: How Judgment Turns from "Gut Feeling" into "Traceable"

> Core criterion: **The framework does not improve factual accuracy; it only improves traceability and resistance to bias.**
> Any use of the methodology as a guarantee of accuracy will fail in the first real adversarial encounter.

This chapter addresses the scenario of "**deriving a judgment from multiple pieces of evidence**": competitor assessment, supplier evaluation, root cause analysis, material verification, option trade-offs, situational assessment. Single-fact Q&A does not require it.

---

## 1. When to Use (Boolean Criteria, Run the Veto Section First)

**Hard veto** (hit = exit, no need to invoke the framework): single-fact Q&A, pure tool invocation, file sending/receiving, installation and configuration; only 1 source and no cross-verification possible → mark "⚠️ single source (uncrossed)" and stop.

**Usage criteria** (after not hitting a veto, satisfy any one):
- The judgment depends on **≥3 independent sources / materials**;
- The judgment is **for someone else to make a decision** (deliverable, briefing, selection, profiling);
- There are **≥2 competing explanations** that need to be ruled out.

> Why run the veto first: using the framework in the wrong place is worse than not using it—running an ACH matrix on a small task is over-engineering, and the reader only sees ritual.

---

## 2. Minimum Slice Table: Take 1–4 Items by Task Shape

| # | Task shape | Take these items | Why |
|---|---|---|---|
| 1 | Material verification / fact-checking | Two-dimensional rating + diagnostic evidence | Score each piece first, then see which one can discriminate between claims |
| 2 | Competitor / market / supplier assessment | Two-dimensional rating + diagnostic evidence + deception detection | The other party has an incentive for selective disclosure |
| 3 | Option trade-offs / root cause analysis | Elimination + key assumption check / premortem | Choose the one "negated by the fewest inconsistent pieces of evidence" |
| 4 | Writing a judgment report | Process skeleton + confidence wording | Conclusions must be worded by grade |
| 5 | Early warning / monitoring design | Indicators first | First write "what should be seen if H is true" |
| 6 | Person profiling | Indicators first + authorization boundary | First confirm the scope of the authorizing entity |
| 7 | Judgment challenged / review | Full anti-bias set | Find implicit assumptions + falsification conditions |
| 8 | Meeting minutes → situational assessment | Institutional posture + two-dimensional rating | The information in authoritative materials lies in "who sets the rules / who provides resources / who gets audited" |
| 9 | External account behavior forensics | Behavior forensics + elimination | First test "whether it is automated," then mechanically falsify one by one |

**Three standing questions (run before any slice)**:
1. Could this piece of evidence **only appear under a certain hypothesis**? (Diagnostic)
2. What **unstated assumptions** is the conclusion built on?
3. Does the other party **have the motive and capability** to make me believe this version?

---

## 3. Two-Dimensional Evidence Rating: Source × Content

**Disease No. 1**: Treating "reliable source" directly as "this piece of information is credible." Reliable people also relay things wrong; unreliable sources occasionally provide first-hand material.

| Dimension | Grade | Meaning |
|---|---|---|
| **Source reliability** | A | Completely reliable (first-hand, verifiable, on record) |
| | B | Usually reliable |
| | C | Fairly reliable |
| | D | Usually unreliable |
| | E | Unreliable |
| | F | Cannot be judged |
| **Content credibility** | 1 | Confirmed by other independent sources |
| | 2 | Probably true |
| | 3 | Possibly true |
| | 4 | Doubtful |
| | 5 | Improbable |
| | 6 | Cannot be judged |

Usage: score each piece of evidence separately, **record the two dimensions independently** (e.g., B2, C3). **A4 is legitimate**—a reliable source with doubtful content is precisely the combination that most needs investigation.

Supporting standard (ICD 203): **5 analytic standards + 9 tradecraft standards**, the core being "source description, expression of uncertainty, alternative analysis, logical argumentation, change notification." Go through them one by one when writing a judgment report.

---

## 4. Conclusion Wording: Must Be Graded, No Bare Assertions

| Tier | Wording | Conditions of use |
|---|---|---|
| Highest | Almost certain / confirmed | Confirmed by multiple independent sources, with no contrary evidence |
| High | Very likely (>80%) | Strong evidence + no substantive counter-evidence |
| Medium | Possible (50–80%) | Evidence supports but there are gaps |
| Low | Unlikely | Evidence weak or alternative explanations exist |
| None | **Cannot be judged** | Insufficient/contradictory evidence |

**"Certain / definitely / without a doubt" appearing alone is a violation.** This is not a style requirement: a bare assertion causes downstream to write "a judgment" into a plan as "a fact," and the error is amplified along the chain.

---

## 5. Competing Hypotheses: Falsify, Not Confirm

When there are ≥2 explanations, use the **ACH eight steps** (structured analysis of competing hypotheses):

1. List all candidate hypotheses (including "none of the above");
2. List all evidence and arguments;
3. Build a matrix: evidence × hypothesis, mark "consistent / inconsistent / not applicable";
4. Refine the matrix (merge synonymous evidence, remove non-diagnostic items);
5. **Rank by "fewest inconsistent pieces of evidence,"** not by "most supporting evidence";
6. For each hypothesis, do "if it were true, what else should be seen"—look for **missing expected evidence**;
7. Report the most likely hypothesis + which evidence it is most sensitive to;
8. Mark **the one piece of information that could overturn it** (falsification condition).

**Diagnostic evidence** is the core: the one piece that could only appear under a certain hypothesis. Evidence shared by all hypotheses (e.g., "the other party is hiring"), no matter how many pieces, does not discriminate.

> Common misuse: turning ACH into "counting support votes." That just adds a table to intuition.

### 5.1 Indicators First (Early Warning Design)

First write "if hypothesis H is true, what should be observed," then attach monitoring:

| Step | Action | Criterion |
|---|---|---|
| 1 | Generate indicators (≥3 per hypothesis) | Indicators must discriminate between hypotheses, not generic health metrics |
| 2 | Classify (leading / coincident / lagging) | Only leading indicators have early warning value |
| 3 | Validation factor screening | When this indicator appears, can other explanations be ruled out |
| 4 | Attach monitoring + set thresholds + define false-alarm handling | An alert without false-alarm handling = ignored next time |

### 5.2 Anti-Bias Trio

| Tool | Question | Output |
|---|---|---|
| **Key assumption check** | Which assumption, once false, flips the conclusion | Assumption list + falsification conditions |
| **Premortem** | Assuming total failure a year from now, what is most likely the cause | Ranked failure causes + early signals |
| **Deception detection** | Why does the other party want me to believe this version | Selective disclosure points + counter-evidence paths |

## 6. Source verification: three high-frequency errors

| Error | Manifestation | Remedy |
|---|---|---|
| **Numbering/version mix-up** | "50 types in the third edition" — actually 66 types / 6 families in the third edition; it is the second edition that has 50 types / 8 categories | Citations of counts must carry the version; **numbers without a version are prohibited** |
| **Self-assessment treated as proven** | Treating the author's own account of effects as independent verification | Find third-party replication or label it "author self-assessment" |
| **Obscure treated as nonexistent** | Writing "the industry has none" because a search found nothing | Write "not found in this search" + search expression + date |

### 6.1 Three distortion points in relayed material (must be restored)

When checking secondhand relayed material, restore three elements: **metric definition / applicable conditions / comparison object**.

1. **Absolute metric described as retention rate** — "the best control group had only 18.8%" is an absolute pass rate, not "retained 18.8% of capability";
2. **Conditions omitted** — "saves 99.1% memory" holds only at a specific context length;
3. **Capability boundary reversed** — describing "text-first" as "text only".

Method: find the primary source (paper/official documentation) and check item by item; rate each claim separately. **No matter how fluent the relayed draft, it cannot serve as evidence.**

---

## 7. Material recency labeling (T1–T4, separate from severity/evidence grade)

| Label | Meaning | Handling |
|---|---|---|
| **T1** | Static fact (standard clause, protocol specification) | Usable directly |
| **T2** | Valid within N months (version number, price, market share) | Recheck before use |
| **T3** | N years old (>1 year) | Framework reference only; numbers must be rechecked |
| **T4** | Time unknown | Must not be cited as fact |

**Upload time ≠ knowledge recency**: material uploaded this year may be based on knowledge from three years ago. Before citing its data/version/definitions, check the original year.

---

## 8. Usage discipline (six brakes)

1. **Minimal slice**: take 2–4 items; injecting the whole framework is prohibited.
2. **No promised effect**: the efficacy of SATs has empirical counterevidence (Chang 2018 et al.); "usable" ≠ "more accurate".
3. **Wording gate**: conclusions without graded wording → treated as incomplete.
4. **Source label**: external material carries source + date + verifiable link; if unverifiable, mark T4.
5. **Authorization gate**: persona profiles are limited to **authorized subjects**; unauthorized → stop and request authorization.
6. **Checkable label**: for output that used the framework, write a line at the end — "Used this time: <slice>; not used: <…>" — so anyone can see at a glance which items were touched.

> Gain-type capability, **does not block the main flow**: not loaded / no hit does not refuse an answer; only the judgment strength is downgraded accordingly.

---

## 9. The six most expensive traps

| Trap | Consequence | Counterexample |
|---|---|---|
| **Two dimensions degraded into one** | Source reliable = content credible | Treating a vendor whitepaper as measured fact |
| **Terminology decoration** | HUMINT/SIGINT/F3EAD appearing in external output | Readers see only performance |
| **Framework mistaken for accuracy** | Assuming ACH makes it more accurate | Methodology only improves traceability |
| **Over-formalization** | Building a matrix on a small task | If the criteria are not met, skip the whole row |
| **Old-version numbers** | Citing counts without a version | "66 types" must carry "third edition" |
| **Binary framing** | Missing an entire class of options | "Either build in-house or buy externally" — there is also hybrid/managed |

**Trap specific to internal material**: treating "the material doesn't mention me" as no problem. The output of internal meetings/documents is classification and responsibility assignment; 0 hits for your own product name = **not in the classification table**, and subsequent resources and audits have no place for it. On receiving material, grep your own product names first; for 0 hits, write the conclusion with the command.

---

## 10. Division of labor with other capabilities

| Capability | What it governs |
|---|---|
| Intelligence analysis (this chapter) | How evidence is weighted, how hypotheses are excluded |
| Multi-perspective lenses (01) | **Generating** multiple perspectives |
| Plan review / tenth man (02) | **Finding holes** |
| Cross-source audit | Auditing whether others' material lies/exaggerates |
| Causal graph | Turning assumptions into causal structure and testing internal logic |

Criterion: **do not use one framework to do four jobs**. The typical symptom of mixing is "the report has a matrix, follow-up questions, and scores, but not a single conclusion".

---

## 11. Output template (eight sections of a judgment report)

1. **Judgment** (one sentence + confidence tier)
2. **Key evidence** (each item with rating + source + date)
3. **Competing explanations and exclusions** (why it is not the other few)
4. **Implicit assumptions** (what would flip if they fail)
5. **Missing expected evidence** (what else should be seen if true)
6. **Falsification conditions** (which piece of information would overturn it)
7. **Indicators and monitoring** (leading indicators + thresholds + false-alarm handling)
8. **Boundaries** (what this did not cover, scope of authorization)

---

**Chapter criterion**: the quality of a judgment report is judged not by how certain it is, but by **how easily it can be overturned by a single new piece of evidence** — a judgment that cannot state its falsification conditions is not analysis, it is a position.
