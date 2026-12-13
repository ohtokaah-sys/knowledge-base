# Gate Design One-Pager · t3

> Reference number families: G (numbers appearing in this template may only belong to these families)

> Usage: when you want to add a "must", fill out this sheet first. **If the five gates do not pass, do not write it as a hard gate**—downgrade it to a note or hint.

## 1. One Sentence

- **Rule**: <one sentence, must be decidable>
- **What it blocks**: <specific failure mode, with examples>
- **What it does not block**: <explicit exclusions, to prevent scope creep>

---

## 2. G1–G5 Qualification (all must pass to qualify as a "hard gate")

| Code | Question | Pass / Fail | Notes |
|---|---|---|---|
| G1 | Is the input actually available in this round's context/state? |  |  |
| G2 | Is the criterion a deterministic comparison, not reliant on an LLM? |  |  |
| G3 | Does the trigger occur **before** the action? |  | No → can only annotate at the exit |
| G4 | Are the costs of false triggers and missed releases symmetric? |  | Asymmetric → note only |
| G5 | Is the LLM used only when semantics cannot be mechanized, and with confidence? |  |  |

> Empirical reference: of a batch of 82 violation candidates, only about 16 qualified. Not qualifying is the norm.

**Where to go when it fails**:

| Failed gate | Downgrade to |
|---|---|
| G1 | Context injection / reconciliation item |
| G2 | Prompt clause |
| G3 | Exit annotation |
| G4 | Note + manual review |

---

## 3. Carrier and Criteria

| Item | Content |
|---|---|
| Carrier layer | Context injection / pre-action interception / post-hoc observation / exit annotation |
| Criteria module | `<pure function name>` (does not import host) |
| Input | <field/file/command> |
| Output | `{verdict: pass|fail|unknown, reason, evidence}` |
| Zero-object behavior | `unknown` (rc=2), **must not pass** |
| Logging | `<log path/table name>`, fields: gate/verdict/reason/input summary/timestamp |

---

## 4. Misjudgments and Escape Hatch

| Item | Content |
|---|---|
| Normal behavior that may be falsely flagged |  |
| Escape hatch (conditions under which it is released) |  |
| Who approves (role name) |  |
| Confirmation code validity period / bound object |  |

> The gate must not issue its own codes. Signing authority rests with someone outside the gate.

---

## 5. Replay Calibration (mandatory before go-live)

| Item | Value |
|---|---|
| Replay window | <last N days> |
| Trigger count/day | <numerator/denominator> |
| Sample size | 50 |
| Mislabel rate | <x%> (broken down into "genuine claims / quoting others' words / hypothetical descriptions") |
| Admission threshold | notes ≤40/day, mislabel ≤10% |

> Writing only "ran replay" = not calibrated.

---

## 6. Go-Live and Decommission

| Item | Content |
|---|---|
| Go-live method | direct live / live after replay (shadow period only for new input forms) |
| Shutdown method | `mode: off` / delete policy section |
| Who notices after shutdown | <alert/daily report/monthly health check> |
| Uninstall drill record | <date + echo> |

---

## 7. Sign-Off

| Role | Name/Role name | Date |
|---|---|---|
| Designer |  |  |
| Independent reviewer |  |  |
| Owner |  |  |
