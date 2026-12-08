# Postmortem Template · t5

> Reference number families: P (only numbers from these families may appear in this template)

> Usage: Start writing within 48 hours after an incident. The goal is not to "explain the past" but to **make the same pattern get automatically blocked next time**.
> Discipline: no blame, no "raise awareness," every P0 has a command-level plan.

---

## 0. Three-line summary

- **What happened**:
- **Impact** (users/data/duration):
- **One-sentence root cause**:

---

## 1. Timeline (to the second, with evidence at each node)

| Time | Event | Evidence (log line/command output/monitoring screenshot) | Who discovered |
|---|---|---|---|
|  | Last success |  |  |
|  | Suspected change |  |  |
|  | First failure |  |  |
|  | Discovery |  |  |
|  | Mitigation |  |  |
|  | Recovery |  |  |

> "No restarts/no changes during the period" must be exhaustively enumerated day by day, not recalled from impression.

---

## 2. Multi-layer root cause

| Layer | Root cause | Whether sufficient to cause the incident if it existed alone | Evidence |
|---|---|---|---|
| Direct trigger |  |  |  |
| Amplifying factor |  |  |  |
| Detection gap |  |  |  |
| Process gap |  |  |  |

**Criterion**: Each layer must answer "if only this layer failed, would the incident have occurred."

---

## 3. Behavioral pattern (not a single event)

| Question | Answer |
|---|---|
| How many times has the same class of problem occurred in the past 6 months |  |
| Why didn't each "fix" block the next occurrence |  |
| What is the common structure between this time and last time |  |

**Recurrence ⇒ structural**, must produce three things:

1. **Structural cause** (which rule/binding is missing that makes recurrence inevitable);
2. **One mechanically checkable binding rule** (written into the gate/process, not left in this document);
3. **Evidence that the next round will be automatically blocked** (fixture/replay/alert screenshot).

---

## 4. Fix list

| ID | Level | Action | Command-level plan | Owner (role) | Deadline | Verification method | Status |
|---|---|---|---|---|---|---|---|
| F-1 | P0 |  |  |  |  |  |  |
| F-2 | P1 |  |  |  |  |  |  |
| F-3 | P2 |  |  |  |  |  |  |

> "Strengthen monitoring" and "raise awareness" are not plans. A plan must be executable and verifiable.

---

## 5. Unconfirmed links (must be explicitly listed)

| Link | Why unconfirmed | How to confirm | What would change if disproven |
|---|---|---|---|
|  |  |  |  |

> Declaring which link is unconfirmed upfront is more readily accepted than sending unconfirmed items out as conclusions.

---

## 6. Revision record

| Version | Date | What changed | Why |
|---|---|---|---|
| v0.1 |  | Initial draft |  |
| v1.0 |  |  |  |

**Convergence criterion**: two consecutive audit rounds with no new 🔴🟡.
