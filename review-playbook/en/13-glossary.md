# 13 · Glossary

> Purpose: This handbook contains quite a few coined terms and abbreviations. **If you don't understand something, look it up here—do not guess from context.** The cost of guessing wrong is treating it as a verified conclusion.
> Each entry gives only a one-sentence definition + the chapter where it first appears; for full context, go back to the original chapter.

---

## 1. Structural notation (distinguish these first, or you will mix them up)

| Notation | Meaning | Do not confuse it with |
|---|---|---|
| **L0–L5** | The six substrate layers: charter→evidence→method→pipeline→hooks→observation | Not maturity |
| **Five maturity levels** | None / paper / someone does it / mechanism exists / self-calibrating (**no letter numbering**) | Not substrate layers |
| **J1–J3** | Judgment layers: J1 mechanical / J2 semi-mechanical / J3 manual | Not substrate layers |
| **E1–E4** | Evidence sources: E1 script-measured / E2 recomputable artifact / E3 model self-report / E4 human relay | Not evidence grade A/B/C |
| **A/B/C** | Literature evidence grade: primary / secondary / pending verification | Not severity |
| **T1–T4** | Material recency: static / within a month / within a year / unknown | Not severity |
| **🔴🟡🟢⚪** | Four severity levels: must fix / should fix / suggested / record | Not used for evidence or recency |

> In one sentence: **layers use L, judgment uses J, sources use E, recency uses T, severity uses emoji; runtime numbering uses two-letter prefixes (check items CK / defects DF / literature AI); structural notation remains single-letter (literature groups D/I/V, architecture principles M), see the registry table in Section 3.**
> There is only one rule: **each number may have only one definition and one meaning**; the history of renames stays in internal records, and process documents must not contain numbers (use names).

---

## 2. Check item registry

> Check item numbers are defined only here; when criteria change in scripts, the name stays the same and the number does not change.

<!-- gen:checks:begin · rendered from source by tools/gen_tables.py, do not edit by hand -->
| Number | Meaning | Level |
|---|---|---|
| CK1 | Whether a claim of "N total items" is consistent with the sum of intervals in the same paragraph | FAIL |
| CK2 | Whether the file count/character count/term count in MANIFEST can be independently recomputed and matched | FAIL |
| CK3 | Whether emoji are defined in the README legend | WARN |
| CK4 | Whether there are more than 5 single-letter notation families | WARN |
| CK5 | Whether chapter numbers are consecutive and cross-references are out of bounds | FAIL |
| CK6 | Whether each table row has the same number of columns as the header | WARN |
| CK7 | Whether code fences are paired | FAIL |
| CK8 | Suspected numbers without a stated basis (count only, no judgment) | INFO |
| CK9 | Whether a table is truncated by a blank line/paragraph | FAIL |
| CK10 | Whether the same letter is used both as a number and as a grade | WARN |
| CK11 | Whether the same number is defined with different meanings in two places | FAIL |
| CK12 | Whether a number is referenced without a definition line | WARN |
| CK13 | Whether prohibited words appear (old notation, vendor names) | FAIL |
| CK14 | Whether process documents (e.g., revision records) contain runtime numbers | FAIL |
| CK15 | Whether second-source recomputation (system sha256sum) matches; speak up when no tool is available | FAIL/INFO |
| CK16 | Whether the delivery package includes its own checker and packaging entry point (can the reader reproduce this gate) | FAIL |
| CK17 | Whether the version numbers of each document and MANIFEST equal the version line in Chapter 10 | FAIL |
| CK18 | Whether all files in the package are registered in MANIFEST (missing registration = no verification on unpacking) | FAIL |
| CK19 | Whether chapter/section references land on real headings (0 parses = the criterion is blind, not passing) | FAIL/WARN |
| CK20 | Whether bolded coined terms/glossary entries in the body have definitions and sources (phantom definitions must be deleted) | FAIL/WARN |
| CK21 | Whether the table of contents/check item table/number family table equal the generator's recomputed result (manual edits turn red) | FAIL |
| CK22 | Whether the expanded interval declarations of number families equal the actual members measured in the body (hidden holes in intervals turn red) | FAIL |
| CK23 | Scanning the whole package for "letter+number": any number that belongs to no registered family and is not on the whitelist is FAIL (off-table numbers must not silently exist) | FAIL |
| CK24 | Every tools/*.py in the package must be runnable with --help and provide usage (a tool that won't run = the reader cannot reproduce) | FAIL |
| CK25 | The "Source" column of the glossary must point to the chapter where that term actually appears | FAIL |
| CK26 | Numbers appearing in assets templates must belong to the family declared in that template's "referenced number families" | FAIL |
| CK27 | Manifest keys must be normalized to POSIX slashes (containing backslashes is a failure, preventing Windows convention drift) | FAIL |
| CK28 | All check numbers actually used by scripts must appear in the registry table (code added but table not updated = red) | FAIL |
| CK29 | The subsection listed as the definition location in the registry table must actually contain definition lines for that family's members (pointing to the wrong subsection = red) | FAIL |
| CK30 | The definition location must not point to the subsection containing the registry table (otherwise the verified object testifies for itself, a circular reference) | FAIL |
<!-- gen:checks:end -->

## 3. Number family registry

> All number families in the book are registered here, **one family per row**; members within a family are not defined repeatedly. Cross-chapter references recognize only this table.
> The checker (CK12) uses this table to determine "whether a number has a source"; numbers outside the table are all considered undefined.

<!-- gen:families:begin · rendered from source by tools/gen_tables.py, do not edit by hand -->
| Family | Meaning | Definition location | Scope |
|---|---|---|---|
| A1–F6 | Two-dimensional evidence coordinates: source reliability A–F × content credibility 1–6, written as A4 / B2 / C3 (A4 is valid: suspicious content from a reliable source) | Chapter 04 §3 | Chapter 04 §3 |
| A, B, C | Literature evidence grade: primary / secondary / pending verification (three letters, no numbers) | Beginning of Chapter 09 (Glossary §1 lists only) | Beginning of Chapter 09 |
| E1–E4 | Evidence source grade: E1 script-measured/cross-hook, E2 recomputable intermediate artifact, E3 model self-report, E4 human relay | Chapter 07 §1 (Chapter 13 §1 synonymous) | Chapter 07 |
| J1–J3 | Judgment layers: J1 mechanical / J2 semi-mechanical / J3 manual | Chapter 07 §1, Chapter 13 §1 | Chapter 07 §1 |
| L0–L5 | Substrate layers: charter→evidence→method→pipeline→hooks→observation | Chapter 00 | Chapter 00 |
| M1–M28 | TOGAF architecture principles (references written as "Principle No. N", not M numbers externally) | Chapter 01 §4.1 | Chapter 01 §4.1 |
| G1–G5 | Five hard gate qualifications | Chapter 06, t3 | Chapter 06 |
| T1–T4 | Material recency labels: static / within a month / within a year / unknown | Chapter 04 §7 | Chapter 04 §7 |
| N1–N5 | Five steps of code review (flowchart node numbers) | Chapter 03 | Chapter 03 |
| S1–S11 | Chapter 09 literature numbers (safety, compliance, quality, and other topics) | Chapter 09 | Chapter 09 |
| W1–W3 | Three-stage rounds of lightweight review | Chapter 02 | Chapter 02 |
| R1–R16 | Chapter 09 literature numbers (review, quality, and engineering practice) | Chapter 09 | Chapter 09 |
| TBD-1…TBD-n | Pending decision item numbers (starting from TBD-1, avoiding fix priority P0–P2) | Chapter 01 | Chapter 01 pending decision items |
| P0–P2 | Fix priority (P0 blocking / P1 current period / P2 record) | Chapter 08 | Chapter 08 |
| D1–D8, I1–I11, V1–V5 | Chapter 09 material numbers, grouped by topic (D design architecture / I intelligence analysis / V verification quality) | Chapter 09 | Chapter 09 |
| AI1–AI9 | Chapter 09 AI/LLM-related papers and evaluations | Chapter 09 | Chapter 09 |
| CK1–CK30 | Mechanical check items | Previous section of this table | Previous section of this table |
| DF1–DF23 | Known defects | Chapter 10 | Chapter 10 |
| SM2–SM4 | Chinese national cryptographic algorithm names (not numbers; referenced by name) | Chapter 05 | Chapter 05 |
<!-- gen:families:end -->

> Letter-reuse check (CK10) compares "a letter used both as an identifier and as a grade" **within the same file only**; cross-file cases are closed out by this table.

## 4. Options and Review

| Term | One-line definition | Source |
|---|---|---|
| **assumption table** | Four-column table: assumption / basis type / which number changes if it fails / when it can be closed | 01 |
| **five gates** | Five checks that must pass before drafting: conclusion strength, billing basis, three-tier timing, three pending items, non-construction scenarios | 01 |
| **non-construction scenarios** | Phone down / on the move / midnight emergency—the three cases that are always missed when only the normal path is written | 01 |
| **items pending decision** | Decisions that change boundaries, listed together with "recommended default + latest decision point + default action" | 01 |
| **self-decide / must-ask** | Implementation changes can be self-decided; changing the basis, deleting things, credentials, and external release must be asked | 01 |
| **three-state comparison** | Current state / Option A / Option B side by side in three columns; a comparison without a "no change" column is a pseudo-comparison | 01 |
| **tenth man (internal)** | Questions assumptions and reasoning node by node from an internal perspective, checking ground truth | 02 |
| **tenth man (external)** | A reviewer from a different source than the author, examining the vehicle, alternatives, and industry practice | 02 |
| **blind reproduction** | N independent paths that do not know of each other hitting the same item—only then is it a real problem | 02 |
| **three-way triage** | Findings fall into three classes: verifiable / already neutralized upstream / speculative; only the first class is acted on | 02/03 (alias: three-way triage of findings) |
| **fix all** | Findings in the **review report** are all fixed in one pass regardless of level; the advisory class in the automated scan queue goes through "tiered disposition" and is not covered by this rule | 02 |
| **ceiling reached** | Meeting the convergence criteria (🔴 cleared + registered + no derivatives for two rounds in the same family), ≠ "stop submitting for review" | 02 |
| **closure ruling** | The four-piece set when formal criteria are not met: state the gap explicitly, downstream citation ban, residual items, named decider | 02 |
| **moving target** | The same criteria family is sent back ≥3 rounds, each round only a syntactic variant ⇒ change the acceptance basis | 02/03 |
| **delivery gate** | A mandatory point installed on the script that every external send must pass through: no review credential, no send | 02 |
| **two ledgers** | Disposition table (what was judged) + to-do queue (how many remain); closure requires both at zero | 03 |
| **one of four verdicts** | Misjudgment / fixed / by design / separate case; each carries fixed evidence, no invented terms allowed | 03 (definition) / 12 (t2 registry template) |
| **tiered disposition** | Three tiers—must do / archive / pending; assign tiers first, then act; do not read advisory items one by one | 03 |
| **criteria family** | A set of judgment rules of the same kind; convergence is assessed by family, not by individual item | 02/03 |
| **phantom fix** | Claimed fixed but not actually changed / changed off the execution path / service still loading old code | 07 |
| **numeric ground verification** | Every number is checked back against the source line number (`sed -n`); no reading whole paragraphs, no relying on paraphrase | 07 |

---

## 5. Gates and Operation

| Term | One-line definition | Source |
|---|---|---|
| **gate** | A mechanism that blocks/annotates/records at an execution point according to deterministic criteria | 06 |
| **G1–G5** | Five hard-gate qualifications: input obtainable, criteria deterministic, before the action, symmetric cost, use fewer models | 06 |
| **carrier layer** | Where the rule attaches: context injection / pre-action interception / post-hoc observation / annotation at the exit | 06 |
| **three states of liveness** | Enabled (on the list + has a manifest) → triggered (has an arm/trigger line) → judged (has a real verdict) | 06 |
| **paper tiger** | Config present, logs present, threshold never hit or code never called ⇒ zero triggers | 06/08 |
| **empty-pass PASS** | A check interface exists but an empty candidate set still returns PASS (**the criteria implementation missed a branch**); it must exit separately as unknown(rc=2) | 03/06 |
| **zero parse** | When data cannot be read or parsing fails (**the data chain is broken**), judge unknown (rc=2, commonly "zero parse judges 2"); never judge 0/PASS | 08 |
| **replay calibration** | Run the criteria against real historical output and report "N triggers/day + sampled mislabel rate" | 06 |
| **replayer** | A script that replays historical output directories by family into the criteria modules; the family list must stay in sync with the criteria modules, otherwise that family hits zero forever (false green) | 06/11/12 |
| **shadow period** | An observation period that only annotates and does not block; **use replay by default instead**, and truly run only for new input forms | 06 |
| **click tax** | The criteria advance by "a human clicking confirm," and that field changes naturally ⇒ red lights become normal and people are trained to ignore them | 06 |
| **absorption regime** | Change "is there a change" to "is there an absorption record"; absorption must carry a source tag and attach to the existing wrap-up chain | 06 |
| **fail-safe** | Intercept "the stop that should have happened did not happen"; the enforcement point sits outside the object and reads both the state surface × heartbeat surface | 06 |
| **false green** | All health checks are normal, but the mechanism has silently failed | 08 |
| **silent degradation** | Truncation, caps, empty passes, dead code shrink capability without reporting an error | 08 |
| **death experiment** | Deliberately inject an error and confirm the mechanism turns red; an all-green positive run is not a substitute | 07 |
| **self-proof ceiling** | Fixtures and criteria share the same source; this can only prove "it acted as designed," not that the criteria themselves are correct | 07 |

> Both output `rc=2`; the difference is the trigger surface: empty-pass is a problem in the criteria implementation, zero parse is a problem in the data chain. When both hit in the same round, fix the data chain first (otherwise the criteria do not even have input).

---

## 6. Intelligence and Security

| Term | One-line definition | Source |
|---|---|---|
| **ACH** | Analysis of competing hypotheses: list all hypotheses and rank by "fewest inconsistent evidence items," not by most supporting votes | 04 |
| **diagnostic evidence** | Evidence that can appear only under one hypothesis; shared evidence, no matter how much, does not discriminate | 04 |
| **indicator first** | Write "what should be seen if H is true" first, then attach monitoring and thresholds | 04 |
| **premortem** | Assume total failure one year out, then work backward to the most likely causes and early signals | 04 |
| **4A** | The four-piece set of account / authentication / authorization / audit; authorization must reach resource level | 05 |
| **cryptographic assessment** | Commercial cryptography application security assessment; determines the algorithm stack and certificate system | 05 |
| **three synchronizations** | Security measures planned, built, and used in sync | 05 |
| **compliance gate** | The first layer of audit-type tasks: the three questions of grading / cryptographic assessment / national cryptography | 05 |

## 7. How to Use This Table

1. When writing external materials, **the first occurrence of a coined term must be given a one-sentence definition**, or directly cite the entry number in this table.
2. During internal team training, cover Section 1 (notation) first, then the criteria—if the notation is inconsistent, everything after it falls apart.
3. When you find a term not in the table: either delete it or add it. **Leaving it in the text unexplained = terminology theater.**

---

**Criterion for this chapter**: In an external document, any term that requires the reader to "guess from context" is a place where the author has not thought it through.
