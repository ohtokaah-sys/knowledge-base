# 12 · Asset Inventory: What Can Be Copied Is the Criteria, Not the Files

> Criterion: **The value of a template lies in "being forced to think things through when filling in the blanks," not in looking good.**
> The first thing to do after receiving a template: delete the columns you won't use, and keep only the ones that will make you get stuck.

---

## 1. Bundled Templates (`assets/`)

| File | Purpose | When to use | Key columns (removing them makes it useless) |
|---|---|---|---|
| `t1-方案假设表.md` | Force assumptions into the open | Before drafting the first version | "Which number changes if this doesn't hold" |
| `t2-审查发现登记表.md` | Make findings adjudicable and convergent | Upon receiving any review comment | One of four verdicts + supporting command |
| `t3-门禁设计一页纸.md` | Judge whether a rule deserves to be a gate | When wanting to add a "must" | G1–G5 + false-flag rate + removal method |
| `t4-实验判据冻结表.md` | Prevent changing criteria after the run | Before a controlled experiment/evaluation starts | Freeze time + sha + changing criteria means a new experiment |
| `t5-复盘模板.md` | From timeline to binding rules | Within 48 hours after an incident | "Structural cause + mechanical rule + evidence" |
| `t6-外部团队落地清单.md` | 90-day roadmap self-check | At project kickoff / end of each phase | Checkpoint pass criteria |

---

## 2. Criteria Card (Not Bundled; Build as Needed)

A criteria card is "the executable form of a rule." Recommended: one card per rule, fixed fields:

```
ID:            GATE-<domain>-<number>
Rule:          One sentence (must be decidable)
Criteria:      Pure function name + input + output (pass/fail/unknown)
Trigger point: pre_action / post_action / output / periodic
Evidence:      Which fields/files/commands need to be read
False-positive risk: Which normal behaviors would be wrongly hit
Escape hatch:  Under what conditions to let through, who approves
Record:        Which log it goes to, which fields it has
Replay:        Which batch of historical data to calibrate with, current trigger rate/false-flag rate
Retirement:    How to turn it off, who will notice after it's off
Owner:         <role name> (not a person's initials)
```

**Minimum viable set**: build only 3 cards at a time; expand after running a full quarter.

---

## 3. Checklists (5 That Can Be Copied Directly)

| Checklist | Item count | Where used |
|---|---|---|
| Five gates before drafting | 5 + 1 meta-gate | Chapter 01 |
| Pre-delivery convergence check | See Chapter 02, Section 9 | Chapter 02 |
| Code review self-audit gaps | 4 categories | Chapter 03, Section 10 |
| Minimum security review table | 8 | Chapter 05, Section 8 |
| Monthly operational health check | 10 | Chapter 08, Section 9 |

> Checklists should not exceed 10 items. Beyond that, nobody reads them—this is a rule of thumb, not a standard.

---

## 4. Script Forms (Interface Conventions for Self-Built Ones)

| Script | Input | Output | Dependencies | Failure behavior |
|---|---|---|---|---|
| **Criteria module** | Structured input (dict) | `{verdict, reason, evidence}` | None (pure function) | Throw exception, don't swallow |
| **Replayer** | Historical output directory + number of days | Triggers/day, false-flag sampling | Criteria module | Zero parses ⇒ rc=2 |
| **Verdict record** | verdict + input summary | One line of JSONL | None | Write failure must be loud |
| **Delivery gate** | File path + sha | allow / block + reason | Review credential directory | Missing credential ⇒ block |
| **Coverage matrix** | Enabled list + policy file | Category × has gate or not | Both must be read | Unreadable ⇒ unknown |
| **Packaging entry** | Delivery directory | `Generate MANIFEST → table comparison + self-consistency check → tar → unpack comparison → digest` | In-package checker or global script | Any step fails ⇒ no package produced |
| **Family range measurement** | Ranges in `tools/registry.yaml` + definition-site files | Measured member set vs registered range; same letter with multiple meanings must be scoped | Standard library only | No members at definition site, range mismatch, missing scope ⇒ rc=3, zero writes |
| **Registry table generation** | `tools/gen_tables.py` reads `registry.yaml` (rows/order/ranges) + `toc_meta.json` / `check_registry.py` / `family_registry.json` (prose) | Table of contents table / checklist table / numbering family table + `--check` comparison result | Standard library only | Insufficient sources, family undefined, duplicate registration, or unregistered file appears ⇒ rc=3, zero writes |

### 4.1 Three Interface Disciplines

1. **Criteria modules do not import the host**: they can be unit-tested, replayed, and called by CI.
2. **Zero objects judged `unknown` (rc=2)**: must not be judged pass.
3. **Script failure must exit non-zero + write log**: empty results silently exiting 0 is the most common source of false green.

---

## 5. Versioning and Naming

| Item | Convention |
|---|---|
| File name | Chinese + hyphens, no spaces, no emoji, no Windows reserved characters |
| Version | `vMAJOR.MINOR`; criteria definition change = MINOR+1; structural rewrite = MAJOR+1 |
| Date | `YYYYMMDD` inside file names, `YYYY-MM-DD` in body text |
| Criteria ID | Stable and unchanging; deprecated ones marked `retired`, never reused |
| Change log | One table at the end: version / date / what changed / why |

---

## 6. How to Build the 7th Template Yourself

1. **Start from a real failure** (not from "there should be one");
2. Write down "which column/question was missing at the time";
3. Add only that column, run three real tasks;
4. Used in all three ⇒ keep; unused in even one ⇒ delete.

Criterion: **Every column in a template must be able to answer "what would be missed if it were deleted."** A column that can't answer that is decoration.

## 7. Desensitization and Sharing

This package can be given directly to external teams because:

- it contains no organization names, hostnames, internal network addresses, or personal materials;
- it contains no credentials, paths, or accounts;
- all numbers are labeled with their basis (measured/estimated/internal distillation); unlabeled numbers are not to be cited as fact.

When you add your own content on top of this, keep to the same line: **methods can be concrete; environment information must be abstract**.

---

## 8. Maintenance Cadence

| Cycle | Action |
|---|---|
| Monthly | Check whether templates are actually used (see how many rows are filled in) |
| Quarterly | Review links and versions in Chapter 09; update defect status in Chapter 10 |
| Semiannually | Replay all criteria cards once; retire those with zero triggers for two consecutive quarters |

**Criterion**: A template nobody has used for a quarter is better deleted than kept—it makes people believe a process exists.

---

**Chapter criterion**: An asset inventory is not a catalog; it is a **mapping of "which item solves which blocker"**. Any asset that cannot name its blocker is a liability.
