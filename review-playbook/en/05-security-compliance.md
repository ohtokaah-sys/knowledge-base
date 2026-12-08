# 05 · Security and Compliance: Turning "Security" into a Design Input

> Core criterion: **The compliance gate is cleared first.** Classification, whether cryptographic assessment (密评) is required, and whether national cryptography is mandated determine the certificate algorithms and authentication methods—get these wrong and you rework.
> Security measures must be **planned in sync** and must not be retrofitted after the fact (the three-sync principle).

Security capability most easily degenerates into two kinds of performance: one is "add encryption and call it secure," the other is "tick the boxes on the classified-protection checklist." This chapter is about **how to ask the security questions correctly**, not about compliance certification consulting.

---

## 1. Knowledge Domain Index: 10 Domains, Load 1–2 as Needed

> Basis: 1,098 capability principles distilled in full from 10 security training handouts (658 pages), with 100% traceability of source page numbers. **This is our distillation taxonomy, not an official exam syllabus.**

| Knowledge Domain | Count | Use When Auditing |
|---|---:|---|
| Information security assurance | 115 | Overall framework, governance, responsibilities |
| Information security supporting technologies | 98 | Identity/authorization/cryptography/PKI |
| Information security management | 125 | Policies, processes, personnel, outsourcing |
| Information security assessment | 101 | Risk assessment, classification, evaluation |
| Security engineering and operations | 140 | Four risk elements, monitoring and audit, patching, incident response |
| Physical environment and network communication security | 76 | Data center, boundary, transmission |
| Cybersecurity supervision | 106 | Compliance, regulatory requirements, notifications |
| Computing environment security | 115 | Host/endpoint/virtualization/containers |
| Secure software development | 118 | SDL, requirements, design, coding, testing |
| Business continuity | 104 | Backup, disaster recovery, RTO/RPO, drills |

**Usage discipline**: load only the 1–2 most relevant domains; **citations must carry page numbers** ("per the quantitative analysis principle in *Information Security Assessment* p34…"); citations without page numbers are invalid. Inferred content must be marked "inferred" and must not be conflated with the source text.

---

## 2. Audit-Type Tasks: Four Layers in Order, Do Not Skip

### Layer 1 · Compliance Gate (First)

First grep the source proposal: `等保 | 密评 | 国密 | SM2 | 双因素 | 留存`.

- **0 hits** = compliance feasibility was not done. And classification/cryptographic assessment/national cryptography determine the certificate algorithms and authentication methods—**get these wrong and you rework**.
- Per the three-sync principle: security measures are planned in sync, built in sync, and used in sync.

> The value of this step is not "finding gaps"—it is **stopping further investment down the wrong technical path**.

### Layer 2 · 4A Completeness

| A | What to Verify | Most Commonly Missed |
|---|---|---|
| **Account** | Provisioning / change / **departure** / decommissioning | Departure process (account lifecycle only covers the first half) |
| **Authentication** | Second factor, credential protection grade | Where credentials are stored, whether they can be exported |
| **Authorization** | **Resource-level** permission model, not channel-level switches | "Denying privilege escalation by legitimate users" (the core of CISP p54) |
| **Audit** | Who / when / which channel / which device / result / retention and tamper-proofing | Only "login succeeded" is logged, not decisions |

### Layer 3 · Cryptographic Governance

| Question | Why It Is Fatal |
|---|---|
| Private key protection grade (where stored, exportable?) | Exportable = total compromise from a single intrusion |
| Forward secrecy (long-term public key used directly for encryption) | Private key leak = all historical traffic decrypted |
| Code-signing private key | The highest-value target for client auto-update, **most often absent from the threat model** |
| National cryptography compliance (SM2/SM3/SM4) | Classification requirements determine the algorithm stack; retrofitting = swapping the certificate system |

### Layer 4 · Governance Mechanisms

- The risk table must have three columns: **prevent / detect / respond**. Missing "detect" = security can only be proven by "nothing happened."
- Single Owner / RACI: two A's is a defect.
- Data flow diagram + trust boundary diagram: without it, "visible but not retained" cannot be mechanically verified.

---

## 3. Five Questions on Permission Isolation (Mandatory When Multiple People Share One Agent/Bot)

| # | Question | What Failure Looks Like |
|---|---|---|
| 1 | Are permissions **resource-level** or channel-level? | "This group can use this bot" = a channel switch |
| 2 | Are access-layer authentication and business-layer authorization **the same set**? | Passing the access layer is treated as authorized |
| 3 | On departure/role change, how are historical sessions and credentials handled? | Only the account is disabled, tokens are not cleared |
| 4 | Can the audit answer "who did what to which resource on which channel"? | Only global logs |
| 5 | Under multi-tenancy, is data visibility bounded by something mechanically verifiable? | "It's checked in the code" but there are no tests |

**Criterion in one sentence**: **access layer ≠ authorization layer**. Treating "can connect" as "authorized to use" is the most common design defect in multi-tenant systems.

---

## 4. Evidence Form: Counts Go into the Report

```
grep -c 'RBAC' 方案.md      → 0
grep -c '离职' 方案.md      → 0
grep -c '密评' 方案.md      → 0
```

Writing the counts directly into the report is more persuasive than "I think it's missing," and it lets the other party verify for themselves.

> This is what "evidence before claims" looks like in the security domain: **it's not that I say you're insecure—it's that these three terms have zero hits in this document**.

---

## 5. Classified Protection / Cryptographic Assessment / National Cryptography: Three Must-Answers

| Item | Must-Answer | Cost of Getting It Wrong |
|---|---|---|
| **Classified protection level** | Which level? Basis for classification? Evaluation cycle? | Wrong control items selected, rework on remediation |
| **Cryptographic assessment** | Does it fall within the scope requiring mandatory assessment? | Required to undergo supplementary testing after go-live |
| **National cryptography** | Is the SM series required? Does the certificate chain support it? | Swap the CA, swap the algorithms, swap the clients |

**Do not issue compliance conclusions on the client's behalf**. The correct output is "per standard X, A/B/C must be satisfied; of these, B has three implementation options, and option two is recommended because…," with the note "final classification is confirmed by the evaluation body."

---

## 6. Supply Chain Security: Audit the Two Lines Separately

| Line | What to Look At | Typical Problem |
|---|---|---|
| **Runtime** | Dependencies, images, certificates actually loaded in production | New at build time, old at runtime |
| **Deliverables** | Release packages, SBOM, signatures, licenses | SBOM inconsistent with artifacts; signing private key in plaintext in CI |

Six-item baseline:
1. **SBOM is generatable and shares the same origin as the artifacts** (not a list patched together after the fact);
2. **CVE reachability is assessed**, not ranked by count—an unreachable high severity is worth less than a reachable medium severity;
3. **Dependencies pinned to versions + lock files**, floating tags prohibited;
4. **Reproducible builds** (same source, same artifact hash);
5. **Artifact signing + verification chain** (who signs, where, how it is verified);
6. **Upgrade path has rollback** (downgrade is possible, not forward-only).

## 7. Security design principles (the 8 written into the plan)

| Principle | Implementation criterion |
|---|---|
| Fail-closed | When input cannot be obtained, the only permitted result is denial |
| Least privilege | Each component gets only the one permission it needs, not "admin convenience" |
| Defense in depth | A single point of failure does not cause total compromise; at least two independent layers of control |
| Explicit trust boundaries | Draw them; every data flow crossing a boundary must have controls |
| Separation of keys and data | Keys are not stored in the same repository or under the same permissions as ciphertext |
| Tamper-evident audit | Append-only writes + independent storage + retention period |
| Visible failure | Failure of a security control must raise an alarm; silent degradation is not allowed |
| Drilled | Backup/failover/emergency response drilled at least once, with records |

---

## 8. Minimum checklist for security review

- [ ] Compliance gate: the three questions of grading/crypto assessment/national cryptography have answers
- [ ] 4A: offboarding process, resource-level permissions, decision-level audit
- [ ] Cryptography: private key protection, forward secrecy, code-signing private key
- [ ] Risk table has all three columns (prevention/detection/response)
- [ ] Data flow diagram + trust boundary diagram exist
- [ ] Supply chain: SBOM, reachability, pinned versions, signatures
- [ ] Alarms on security control failure (not silent)
- [ ] Emergency/rollback drilled at least once

---

## 9. Boundaries and red lines

1. **Do not fabricate**: any supplement beyond the principles is marked "inference"; page numbers must not be invented.
2. **Do not overreach**: tasks unrelated to security do not load the security framework.
3. **Do not promise compliance**: the output is "what needs to be satisfied," not "you are already compliant."
4. **Do not substitute for assessment**: grading, crypto assessment, and penetration testing must be performed by qualified institutions.

---

**Criterion for this chapter**: the quality of a security plan is not judged by how many controls it has, but by **"when a given control fails, how quickly will you know."** If you cannot answer that, the rest is paper.
