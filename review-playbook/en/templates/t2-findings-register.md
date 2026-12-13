# Review Findings Register · t2

> Reference ID families: W (IDs appearing in this template may only belong to these families)

> Usage: **Open the table the moment any review comment arrives**. The purpose is not record-keeping, it is **adjudication** and **convergence**.
> Four verdicts only; no invented terms.

## 1. Findings Register

| ID | Source | Location (file:line / paragraph) | Original text (≤80 chars) | Category | Verdict | Supporting command/output | Disposition | Round |
|---|---|---|---|---|---|---|---|---|
| F-001 | External model A |  |  | Verifiable / Already neutralized / Speculative | Misjudgment / Fixed / By design / Separate case | `sed -n '42p' f.md` → … |  | W1 |
| F-002 |  |  |  |  |  |  |  |  |

### Verdict Entry Rules

| Verdict | Must attach |
|---|---|
| **Misjudgment** | One reproducible counterexample command + output |
| **Fixed** | commit or `file:line` |
| **By design** | Why acceptable (which upstream guarantee prevents this path) |
| **Separate case** | New ledger ID (no ID = item hangs in the air) |

> Only the "Verifiable" category warrants action. For speculative items, one sentence of rationale each; no changes.

---

## 2. Disagreements and Blockers

| Item | Blocker type (structural / adjudication gap / non-blocking) | Hit count across three models | Lead reviewer's ruling | Basis for ruling |
|---|---|---|---|---|
|  |  |  |  |  |

**Rules**:
- Only "touching modules/interfaces/data models" constitutes a structural blocker;
- An adjudication gap must be rewritable as a binary choice that is "closable within half a day without writing code";
- Three models all writing "not implementable" **does not compound into a stronger conclusion**—classify item by item.

---

## 3. Two Ledgers (both must reach zero)

| Ledger | Scope | Current count | Evidence of zero |
|---|---|---|---|
| Disposition table | What verdict was given for each finding |  |  |
| To-do queue | How many items remain unclosed |  |  |

> Filling only the disposition table → the queue still reports unclosed items; closing only the queue → the disposition table still reads "undetermined".

---

## 4. Convergence Status Statement (paste at top of deliverable)

```
Round: N rounds / M independent audits
Finding trend: 🔴 a→b→c, 🟡 d→e→f
Formal criteria met: yes / no (no → qualitative convergence rationale)
Remaining items: unfixed x / needs authorization y / untested z (respective gate-closing conditions)
Why deliver now: one sentence
```

- [ ] 🔴 cleared to zero
- [ ] 🟡🟢 all registered
- [ ] Same criteria family shows no new dimension for two consecutive rounds
- [ ] Only latest version reviewed (sha consistent)
- [ ] Unclosed items explicitly state "acknowledged unresolved ≠ risk closed"
