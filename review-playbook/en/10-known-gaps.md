# 10 · Known Defects (Declarative)

> This chapter does one thing only: **mark the places you will trip over before you trip over them.**
> No process narrative, no "we'll fix it later." Each entry states: defect / impact / status / mitigation.
> Version: v2.5 (2026-12-08). Status updated entry by entry at next quarter's review.

---

## 1. Coverage and Audit Scope (what you most need to know first)

| # | Defect | Impact | Status | Mitigation |
|---|---|---|---|---|
| DF1 | External dual-model review covered 3 of the 14 body chapters (00–13): 00, 06, 13; the rest were self-reviewed; the README and 6 templates were not sent for review | Remaining chapters may contain omissions from same-source self-review | Declared; review conducted on a copy, report not included in the package | When using, send any chapter you are unsure about for a separate external review |
| DF2 | This package did **not** undergo three-model parallel audit (cost/time trade-off) | No "multi-source agreement" layer of evidence | Not done | Before high-risk adoption, run an external three-model audit yourself |
| DF3 | Chapter 09 references were not verified online entry by entry | Grade A entries are classic literature (author/year verifiable); Grade B/C may have version drift | Annotated by evidence grade | Verify per Chapter 09 discipline before citing |

---

## 2. Boundaries of the Methodology Itself

| # | Defect | Impact | Status | Mitigation |
|---|---|---|---|---|
| DF4 | Depends on organizational authorization and independent reviewers; **not a purely technical solution** | Without maker-checker, all 🔴 determinations degrade to self-assessment | No substitute | Missing independent review ⇒ escalate risk one level; low risk not permitted |
| DF5 | External multi-model review has systematic bias (position bias, length bias, self-preference) | Multi-model agreement ≠ independent evidence | Annotated in 02/09 | Check the `model` field first; change source for at least one path |
| DF6 | Convergence on long documents is **qualitative**; "🔴 cleared" is unreachable on long documents | Cannot mechanically answer "is the review done?" | Follow the four-piece closure ruling | Must explicitly declare "formal criteria not met + why delivering now" |
| DF7 | The intelligence framework **does not improve accuracy**, only traceability and bias resistance | Using ACH does not mean judgments are more correct | Empirical counter-evidence exists (Chang 2018 et al.) | Conclusions must carry graded wording and falsification conditions |
| DF8 | Gate G1–G5 are **necessary conditions, not sufficient conditions** | All passing may still mean false blocking | Governed by post-launch false-flag rate | Admission line ≤10%; two consecutive quarters over threshold ⇒ take offline and redesign |
| DF9 | Replay calibration depends on historical data; **new input forms cannot be replayed** | New platform fields/new hook inputs cannot estimate false flags | Only real shadow period | Only two exceptions (see 06 §7.1); otherwise no substituting calendar time for evidence |
| DF10 | Fixtures have a **self-verification ceiling** (fixtures and criteria share the same source) | "All green" may only prove actions were performed as designed | Requires independent judgment chain, high cost | Add at least one reverse control that does not import the implementation under test |
| DF11 | Coverage/reconciliation gates inherently cannot pass G3 (only possible after the fact) | Cannot claim "blocked" | Carrier limited to exit annotation + rc=1 | Report as "reconciliation," not "interception" |
| DF12 | "False-flag rate ≤10%" is an empirical threshold, not universal | High-noise businesses will be misjudged as non-conforming | Marked as empirical value | Adjust per business noise baseline, but adjustments must be published |

---

## 3. Numbers and Conventions

| # | Defect | Impact | Status | Mitigation |
|---|---|---|---|---|
| DF13 | 40 plugins / 500+ methods / 1800+ scripts / 82→16 / ¥0.12–0.21 are all **single-environment measurements** | Extrapolation to other teams will distort | Marked "measured scope/upper-bound estimate" | Treat as order-of-magnitude reference, not target values |
| DF14 | CISP 10 domains 1,098 items, TOGAF 28 items are **our distilled rewrites**, not official numbering | Citing as "Standard clause X" will be wrong | Noted in 05/09 | Externally write only "based on its ideas, we summarize as…" |
| DF15 | Cost figures are not tied to bills; they are estimates from public price lists | Actual expenditure may deviate | Marked "non-bill" | Defer to actual bills |
| DF16 | Cross-session/cross-batch cost accumulation has **no ready-made script**; requires manual merging | Large-project costs may be underestimated | Declared | Budget by "rounds × unit price" at project initiation, not by session |

---

## 4. Friction Encountered in Use

| # | Defect | Impact | Status | Mitigation |
|---|---|---|---|---|
| DF17 | Without a host capable of "interceptable execution process," Chapter 06 can only land about 60% | Context injection, exit annotation, state hooks missing | 06 §16 provides CI-equivalent form | Do layer B (CI) first; do not force layer C |
| DF18 | The six templates are heavy for small teams | Degenerates into form-filling ritual | Chapter 12 requires "delete unused columns" | Start with only t1 + t2 |
| DF19 | The three-way triage requires one training session | Without training, speculation is treated as verifiable | No built-in validation | Test with 5 items on the spot: "can you paste a command for it?" |
| DF20 | Too many criteria will conflict with each other | False-block rate rises; eventually the whole group turns them off | Recommend 3 at a time | Replay all criteria quarterly; retire zero-trigger ones |
| DF21 | External review's judgment of "not implementable" is often conservative | Will kill feasible solutions | Chapter 02 provides structural/adjudication gap classification | First rewrite into one action; escalate only if rewrite fails |
| DF22 | The two families `A/B/C` (Chapter 04 evidence two-dimensional coordinates, A–F×1–6) and `A/B/C-literature` (Chapter 13 literature grades) are still rendered as prose, not measured member by member | When these two families change wording, the table will not turn red | Other families are measured at definition sites (non-conforming ⇒ rc=3); these two families only truthfully mark scope in the table | To mechanically verify, first define member regexes for them |
| DF23 | Family interval measurement is based on "definition-site files"; when the definition site itself is wrong, measurement errs together with registration | The self-verification ceiling moves from "table=source" up to "source=body text" but still exists, only narrowed to definition sites | CK23 only guarantees letters are registered, not that meanings are correct | When changing key family definitions, manually review consistency between definition site and table |

---

## 5. Revision History

> Revision history is not distributed with the package. This chapter retains only defects that **still hold**.

## 6. What This Chapter Explicitly Does Not Promise

1. **No promise of results**: there is no data showing "use this system and accidents drop by X%."
2. **Not a compliance conclusion**: Chapter 05 is about "how to ask the right questions," not certification consulting.
3. **Does not replace professional assessment**: classified protection evaluation, cryptography assessment, and penetration testing must be performed by qualified institutions.
4. **No guarantee of cross-organization portability**: the method is transferable; the enforcement vehicle must be localized.
5. **No guarantee that numbers extrapolate**: all measured numbers are single-environment figures.

---

## 7. How to Update This Chapter

- Before each external release, check the status of DF1–DF23 item by item;
- Do not delete resolved items; mark them `resolved + version number`;
- New items must state "impact" — if you cannot write the impact, it is not a defect, it is a preference.

**Criterion**: the length of this chapter should **grow slowly**. If it never changes, no one is actually using this system.
