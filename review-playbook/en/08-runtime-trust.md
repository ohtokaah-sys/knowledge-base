# 08 · Operational Trustworthiness: Zero Alerts Does Not Mean Normal

> The most expensive class of defect in a system: **it does not report an error, it just quietly does less**—retrieval returns less content, auditing covers only half, alerts never sound.
> Criterion: **configured ≠ loaded ≠ triggered ≠ judged.** The four states must be evidenced layer by layer; missing any layer makes it a paper tiger.

---

## 1. Three Kinds of False Green

| Type | Manifestation | Why it is expensive |
|---|---|---|
| **Silent degradation** | Truncation, empty-pass PASS, error branches becoming dead code | No one knows capability has shrunk |
| **Paper tiger** | Thresholds that can never be hit, hardening code that no one calls | Makes the gate look green |
| **Missing observation surface** | Wrong metric denominator, stale derivatives, logs no one parses | Making the right decision with the wrong data |

What the three share: **every health check reports normal.**

---

## 2. Silent Degradation Audit: Three Steps, No Skipping

### Step 1: Read-only scan (never modify while scanning)

Scan four root directories simultaneously (scripts / plugins / skills / scheduled tasks), excluding backup files. Regex family:

```text
\[:\s*[0-9]{3,}\]                    hardcoded slice cap
\.\.\.[0-9]{3,}                      ellipsis-style cap
(MAX_?\w+|LIMIT|BATCH_SIZE)\s*=\s*[0-9]+   named constants
\|\s*head\s+-n?\s*[0-9]+             pipe truncation
截断|最多|上限|truncat               self-disclosure in comments
不超过\s*[0-9]+\s*字 | max_tokens\s*=\s*[0-9]+   caps in prompts/request parameters
```

Record each hit as "file:line number + original code", **do not change anything yet**.

**Not finding it in code ≠ no truncation**: caps may be written in prompt text, request parameters, or model defaults; regex scanning of code catches none of them.

**When three layers are capped simultaneously, lifting only one layer is as good as no change**: prompt limits to "40 characters" → the model stops on its own; `max_tokens=600` → hard cut at the token; then `[:200]` on write to storage → everything before is wasted. Before changing, first tabulate "at which layers and to what value the same field is limited", then verify layer by layer after the change.

### Step 2: Point-by-point classification (misclassification is worse than no classification)

| Class | Criterion | Action |
|---|---|---|
| **Self-imposed limit** | No reason, purely "afraid it's too long / afraid of cost", downstream needs the full text | Fix |
| **Disclosed cap** | Already stated in comments/return values/docs | Generally leave alone |
| **Design tradeoff** | Has an explicit reason (noise, token budget, cost) | Leave alone, but must be able to cite the reason on the spot |
| **Incident guardrail** | Introduced by a specific incident and anchored by a comment | **Leave alone**—changing it will recur the incident |
| **Paper tiger** | Threshold/condition can never be hit, zero triggers | Change the enforcement method, not the parameters |

Key points:
- A comment explaining a reason ≠ design tradeoff—confirm whether the reason **still** holds today.
- "Disclosed" and "silent" are two different things: a cap may exist, but the user must be able to see it.
- Retraction is allowed: if classified wrong, write "retracted, reason: X" on the spot; cheaper than forcing a change.

### Step 3: Remediation ladder (priority high to low)

1. **Segmented full coverage**—anything that can be auto-segmented/chunked gets full coverage, no truncation (preferred);
2. **Change config/raise cap**—cannot segment but the cap can be read from a single config point;
3. **Explicit annotation**—when a cap truly must remain, the response body carries `truncated: true` + original length;
4. Only last, raise the number (treats the symptom, and you will hit it again next time).

---

## 3. Observation Surface Integrity: Zero Parses Must Be Judged 2

| Check | Criterion | False-green form |
|---|---|---|
| **Metric denominator** | Which channel does the denominator come from? Has it been intentionally superseded? | Using the old channel as denominator, the ratio always looks good |
| **Derivative time upper bound** | Compare derivative `max(ts)` / mtime side by side with the source of truth | Retrieval "can't find new content", actually the index is stale |
| **Trigger existence** | Does the production script have a cron/timer/consumer? | No trigger ⇒ necessarily stale, not a bug |
| **Log parseability** | Does the log-writing format = the log-reading parser? | Format changes, parsing hits a constant 0, still reports green |
| **Residual state fields** | Is `paused/disabled` treated as "not triggered"? | Inspection paused for months, the pipeline is still being consumed |
| **Dual-source verdict conflict** | Two in-house monitors give opposite conclusions | Means at least one criterion is wrong |

**"Zero parses" is a legitimate result and must be judged `UNKNOWN/2`, never 0 or PASS.** Treating "no data obtained" as "no problem" is the most fundamental defect of the observation surface.

---

## 4. Monitoring Check Items: First Prove the Criterion Itself Is Correct

An alert with a wrong criterion is more expensive than no alert—it makes people start ignoring the entire channel.

### 4.1 Four Principles of Alert Handling (default behavior contract)

1. **Report only what truly needs human intervention**: criterion red/green semantics / deleting archived data / identity files / external publishing / credentials / evidence self-contradiction / automated handling failing 3 consecutive times. Everything else is auto-handled, zero output.
2. **Fix what can be fixed yourself, do not report to a human**: target no longer exists ⇒ cancel; already prepared and written ⇒ auto verify (attach rc); same path repeated in a short time ⇒ merge and keep the last. **Immediately re-verify the postcondition after handling** (take the criterion that was judged and judge it once more); do not assume "command rc=0 = handling succeeded".
3. **Scheduling: never modify the same file concurrently with a normal task**: file-level lease check—belongs to a running task ⇒ queue; recently prepared by another task ⇒ queue; auto-retry after the conflicting party completes. Forbid "back up first then force-modify" to bypass the lease.
4. **If you cannot judge, hand it to a human, do not guess**: keep the ledger + write clearly "the reason it cannot be judged + the one specific question a human needs to answer", summarized into one entry.

### 4.2 Push Contract: Give Only "Number + Impact + Suggestion"

```
N unresolved (classified counts) | oldest Xh
Impact: <one sentence>
Suggestion: <self-decide or must-ask>
Details: <one reverse-lookup command, do not list paths>
```

- The original detail text is **written to disk** for reverse lookup, not included in the push;
- **Fingerprint identical to the previous round ⇒ output empty ⇒ silent**;
- If the ledger cannot be read, **speak up**; do not treat it as "no pending items".

Criterion: after the change, measure both ends on the same data — "detail row count / path count before the change → row count / path count after the change." Reporting only "streamlined" does not count.

### 4.3 "N unresolved items" bucketed by lifecycle

| Bucket | Criterion | Push? |
|---|---|---|
| Past window, unprocessed | Real problem | Push |
| In progress within window | Normal | Don't push |
| Not expired but rollback point not present | Genuinely dangling (check the scheduling queue for evidence) | Push |

**Counting "status not yet closed" is the wrong measure** — the number grows monotonically, the asserted object does not exist, and every round pushes the same sentence.

Always compare timestamps in the same time zone. Mixing UTC and local time introduces a time-zone offset and miscounts the buckets.

---

## 5. Alert noise: three structural root causes

Noise of the "only one item pending judgment per push" kind is neither a fault nor a threshold problem:

| Root cause | Mechanism | Fix |
|---|---|---|
| **Dedup signature includes the scan-window path list** | The window changes every round ⇒ dedup fails | Signature uses only stable fields (rule + normalized object + target domain) |
| **Watch set includes the machine's own state files** | Rewritten on every schedule ⇒ gate stays open | Exclude own state files |
| **Judgment fingerprint anchored to whole-file sha** | Any unrelated edit expires everything ⇒ permanent oscillation | Anchor the "relevant section" or a "structural fingerprint" |

Noise reduction must change **routing** along with it (bookkeeping reminders are absorbed by the editor, not pushed to a person). **Adjusting only the frequency = making the interruption slower.**

---

## 6. Command-text match ≠ behavior occurred

When the criterion takes "command text" as its object: a URL / domain / program name appearing in a command is just data; it does not mean network egress occurred.

The criterion must land on "the first word of the command segment is an egress client, or the output pipe connects to one":
- Split into segments on `| || && ;` and newlines (do not split inside quotes);
- Skip prefix words `sudo/env/timeout/xargs` and `VAR=x` assignments;
- Take the first word and compare against the program-name table.

Same-family noise reduction may only change the **dedup key**; it is forbidden to substitute a longer inspection period or a raised threshold — that suppresses true positives along with the noise.

---

## 7. Incident postmortem: four stages

| Stage | Goal | Key trap |
|---|---|---|
| **1 Timeline reconstruction** | Event chain accurate to the second, with evidence at each node | "No restarts during the period" must be exhaustively checked day by day, not recalled from impression |
| **2 Root cause analysis** | Decompose into independent layers, each capable of causing the incident alone | Ask only "if only this layer had failed, would the incident have occurred" |
| **3 Fix list** | P0/P1/P2 grading, each item with a concrete plan | "Strengthen monitoring" is not a plan |
| **4 Iterative convergence** | Two consecutive rounds with no new 🔴🟡 | Each version carries a correction log table |

### 7.1 Recurrence means structural

When the same class of problem appears a second time, fixing it instance by instance is equivalent to not fixing it. The output must be three things:
1. **Structural cause**: which rule/binding is missing that makes it **necessarily** recur in the process;
2. **One mechanically checkable binding rule** (written into the gate/process, not left in the postmortem document);
3. **Evidence that the same shape will be automatically blocked next round.**

Criterion: if the sentence answering "why does this keep happening" can only end with "I'll be more careful next time" ⇒ the root cause has not been found.

⚠️ When a fallback mechanism is already alerting, what is usually missing is not capability but the **closing action**. If the audit catches it and it still recurs ⇒ do not strengthen the detector; go fill in the binding action in the process.

### 7.2 "Evidence points to" ≠ "proven"

When the root cause is challenged ("it's always been stable, it can't be this"), **do not restate the previous round's reasoning**; gather three independent pieces of evidence afresh:

1. **Three-point timeline closure**: last success time vs. suspect change time vs. first failure time. A failure count of `=1` means first occurrence ⇒ "always failing" is disproven on the spot;
2. **Independent reproduction**: run a **read-only** dry-run with parameters verbatim identical to production;
3. **Determine direction first from error-code semantics**: the same number means completely different things in different subsystems; investigating under the wrong semantics wastes a long detour and "looks like sufficient evidence."

Only when all three pieces of evidence are in hand may you say "the root cause was not misidentified." The wrap-up must explicitly list "**links not yet proven**" — declaring which link is unproven is more readily accepted than sending unproven items out as conclusions.

---

## 8. Change management: two phases + rollback point

| Stage | Practice | Criterion |
|---|---|---|
| **phase 1 warning** | New rules only annotate, do not block; observe mislabels | Mislabel rate is computable |
| **phase 2 blocking** | Switch to live after reaching the admission line | Has an uninstall drill |
| **Rollback point** | Before each change step, leave an executable rollback (backup + command + verification) | Rolled back once |
| **Observation window** | `≥ max(72h, 2× minimum scheduling period, one full business cycle)` | Use simulation for ultra-long cycles |

**Iron rule**: before changing a resident service, answer two questions — who can restart it? How do you verify after restart? If you cannot answer the second, do not change it; write the status as "code changed, pending restart to take effect," not "fixed."

---

## 9. Monthly operational health check (10 items)

- [ ] Every gate has a live judgment record, not only shadow
- [ ] Trigger counts and mislabel rates are quantified (not "feels fine")
- [ ] All derived indexes have mtime within 24h (or are explicitly batch jobs)
- [ ] No `paused/disabled` inspection for more than 7 days
- [ ] No "zero parses" recorded as 0/PASS
- [ ] Alert pushes average ≤4 lines and include impact and recommendation
- [ ] The same alert family has not recurred more than 3 times within 30 days
- [ ] Every 🔴 fix has a consistency echo
- [ ] The most recent rollback drill is within 90 days
- [ ] All P0 items in the postmortem list are closed

---

**Criterion for this chapter**: credibility is not judged by "is there monitoring," but by **"when the monitoring itself breaks, who will find out."** If you cannot answer that, every green light is just a default value.
