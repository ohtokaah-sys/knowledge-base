# Assumption Table for the Plan · t1

> Reference numbering families: TBD (numbers appearing in this template may only belong to these families)

> Usage: fill this in **before** drafting the first version. Every row must be able to answer the third column; delete any row that cannot—it does not affect the conclusion.
> Only four types of basis are allowed: source code read / measured / estimated / secondhand. Anything marked "estimated" must give a range.

| # | Assumption | Basis type | Which number/conclusion changes if it does not hold | When it can be closed by measurement | Current status |
|---|---|---|---|---|---|
| 1 | Example: single-instance memory ceiling 4 GB | Source code read | Instance count ceiling drops from 12 to 6 | One stress-test probe | Open |
| 2 | Example: peer supports long-lived connections | Vendor documentation (secondhand) | Real-time push is void; fall back to polling | First day of integration testing | Open |
| 3 |  |  |  |  |  |
| 4 |  |  |  |  |  |
| 5 |  |  |  |  |  |

---

## Self-check

- [ ] Every row's third column states "which number/conclusion", not "has an impact"
- [ ] "Secondhand" assumptions do not exceed half the total
- [ ] Every "estimated" entry has a range
- [ ] No "permanently dangling" rows (the fourth column must state a time point)
- [ ] Total assumptions ≤10; more than that means the plan boundary is not clearly defined

---

## Items pending decision (things that change the boundary, listed together)

| # | Item | Suggested default | One-sentence reason | Latest decision point | Default action if undecided |
|---|---|---|---|---|---|
| TBD-1 |  |  |  |  |  |
| TBD-2 |  |  |  |  |  |

> Mnemonic: changing implementation = decide yourself; changing definitions = must ask; deleting things = must ask; adding audible output = decide yourself.

---

## Non-build scenarios (write out the system behavior once for each)

| Scenario | System should behave as | Reverse test (how to prove it really does) |
|---|---|---|
| Phone put down (no human operation) |  |  |
| In motion (network switching) |  |  |
| Midnight emergency (unattended) |  |  |
