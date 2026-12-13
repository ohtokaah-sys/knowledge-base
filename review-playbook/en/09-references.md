# 09 · Reference Materials: What We Have Read, and What Can Be Cited Directly

> Usage discipline, stated up front:
> 1. **Re-verify before citing.** This table provides "entry points," not "guarantees of the correctness of conclusions."
> 2. **Counts must carry a version** ("66 techniques" is the third edition, "50 techniques" is the second edition—citing the wrong version is stating the wrong fact).
> 3. Entries marked C **must not be cited as verified fact**; those marked B are secondhand distillations—check against the original before use.
> 4. Standards/regulations have recency: cite the year and version, not phrases like "latest version."

**Evidence grade (letter system, strictly separate from severity icons)**: **A** firsthand, publicly verifiable (standard text/official documentation/classic paper) | **B** secondhand (textbook/survey/internal distillation; direction usable, details to be verified) | **C** to be verified (internal records only, not publicly reviewed)

---

## 1. Design and Architecture

| # | Material | Type | Where used | Grade |
|---|---|---|---|---|
| D1 | TOGAF Standard, 10th Edition (The Open Group) | Standard | Ch. 01 ADM slices, architecture governance | A |
| D2 | Bass, Clements & Kazman, *Software Architecture in Practice* (4th ed.) | Textbook | Quality attributes, tradeoffs | A |
| D3 | Kazman, Klein & Clements, *ATAM: Method for Architecture Evaluation* (SEI, 2000) | Method | Architecture evaluation, scenario-driven | A |
| D4 | Nygard, *Documenting Architecture Decisions* (2011, ADR) | Practice | Decision traceability | A |
| D5 | ISO/IEC 25010 (Systems and software quality models) | Standard | Quality attribute classification | A |
| D6 | ISO 31000 (Risk management) | Standard | Three-part risk structure | A |
| D7 | Brooks, *No Silver Bullet* (1986) | Paper | Essential vs. accidental complexity | A |
| D8 | Internal TOGAF distillation: 28 principles in four groups + five-step slicing | Internal method | Ch. 01 | B |

> Note: The 28 principles are **our distillation and rewriting of TOGAF**, not clause numbers from the standard text. When citing, write "drawing on TOGAF's architecture governance ideas, we summarize as…," not "TOGAF Principle No. 12."

---

## 2. Review, Quality, and Engineering Practice

| # | Material | Type | Where used | Grade |
|---|---|---|---|---|
| R1 | Fagan, *Design and Code Inspections to Reduce Errors in Program Development* (IBM Systems Journal, 1976) | Paper | Institutional origin of code review | A |
| R2 | Google Engineering Practices — Code Review Developer Guide | Official documentation | Review granularity, LGTM culture | A |
| R3 | Weinberg, *The Psychology of Computer Programming* (1971, egoless programming) | Book | Review culture, depersonalization | A |
| R4 | OWASP ASVS (Application Security Verification Standard) | Standard | Security review checklist | A |
| R5 | Microsoft SDL | Practice | Security development lifecycle | A |
| R6 | NIST SP 800-218 (SSDF) | Standard | Secure development framework | A |
| R7 | SLSA (OpenSSF) | Framework | Supply chain integrity levels | A |
| R8 | CWE Top 25 / CVSS | Checklist/scoring | Defect classification and rating | A |
| R9 | ISO/IEC/IEEE 29119 (Software testing) | Standard | Test process and documentation | A |
| R10 | IEEE 829 (Test documentation, historical standard) | Standard | Test plan structure | A |
| R11 | Jia & Harman, *An Analysis and Survey of Mutation Testing* (2011) | Survey | Death experiments/mutation controls | A |
| R12 | Claessen & Hughes, *QuickCheck* (ICFP 2000) | Paper | Property testing | A |
| R13 | Meyer, *Design by Contract* (1992) | Method | Pre/postconditions | A |
| R14 | Forsgren, Humble & Kim, *Accelerate* (2018, DORA) | Book/research | Delivery metrics | A |
| R15 | Google SRE Book (2016) and Workbook | Book | SLOs, error budgets, postmortem culture | A |
| R16 | Allspaw & Robbins, *Blameless PostMortems* (2012) | Article | Postmortems without blame | A |

---

## 3. Intelligence, Judgment, and Decision-Making

| # | Material | Type | Where used | Grade |
|---|---|---|---|---|
| I1 | Heuer, *Psychology of Intelligence Analysis* (CIA, 1999) | Book | Cognitive biases, origin of ACH | A |
| I2 | Heuer & Pherson, *Structured Analytic Techniques for Intelligence Analysis* (3rd ed., 2019) | Book | 66 techniques / 6 families; ACH, key assumptions, premortem | A |
| I3 | ODNI, *ICD 203: Analytic Standards* | Standard | 5 analytic standards + 9 tradecraft standards | A |
| I4 | Admiralty Scale (source reliability A–F × content credibility 1–6) | Method | Ch. 04 two-dimensional rating | A |
| I5 | Chang, Berdini, Mandel & Tetlock, *Restructuring Structured Analytic Techniques in Intelligence* (2018) | Paper | Counter-evidence on SATs effectiveness: usable ≠ more accurate | A |
| I6 | Dhami et al. (2024, SATs effectiveness research) | Paper | Same as above, supplementary evidence | B |
| I7 | Hulnick, *Why Spy? An Inquiry into the Nature of Intelligence* (2006) | Book | Institutional limits of intelligence | B |
| I8 | Tetlock & Gardner, *Superforecasting* (2015) | Book | Probabilistic expression, calibration | A |
| I9 | Klein, *Performing a Project Premortem* (HBR, 2007) | Article | Premortem | A |
| I10 | Kahneman, *Thinking, Fast and Slow* (2011) | Book | Bias checklist | A |
| I11 | Popper, *The Logic of Scientific Discovery* (1959) | Book | Falsification before confirmation | A |

> ⚠️ Version trap: SATs third edition is **66 techniques / 6 families**; 50 techniques / 8 categories belongs to the second edition. This is the most frequently misquoted item in secondary sources.

---

## 4. Security and Compliance (Chinese Context)

| # | Material | Type | Where Used | Grade |
|---|---|---|---|---|
| S1 | GB/T 22239-2019 (Baseline for Classified Protection of Cybersecurity, Classified Protection 2.0) | National standard | Classification and control items | A |
| S2 | GB/T 39786-2021 (Baseline for Information System Cryptography Application, basis for cryptographic evaluation) | National standard | Cryptographic evaluation scope and requirements | A |
| S3 | GB/T 18336 (Information technology security evaluation criteria, identical adoption of ISO/IEC 15408) | National standard | Security evaluation | A |
| S4 | Specifications for commercial cryptography application and security evaluation (SM2/SM3/SM4) | Specification | National cryptographic algorithm stack | B |
| S5 | CISP training material system (10 domains, 658 pages; we distilled 1,098 items) | Textbook | Chapter 05 knowledge domain index | B |
| S6 | ISO/IEC 27001 / 27002 | Standard | ISMS | A |
| S7 | NIST SP 800-61 (Incident Response) | Standard | Incident response process | A |
| S8 | NIST SP 800-160 (Systems Security Engineering) | Standard | Security design | A |
| S9 | ISO/IEC 42001 (AI Management System) | Standard | AI governance | A |
| S10 | NIST AI RMF 1.0 (2023) | Framework | AI risk | A |
| S11 | EU AI Act (2024) | Regulation | Compliance boundary (where applicable) | A |

> The number in S5 (1,098 items) is **our distillation result**, not an official item count. When citing, state "based on our distillation of 10 sets of lecture notes."

---

## 5. Verification, Experiments, and Measurement

| # | Material | Type | Where Used | Grade |
|---|---|---|---|---|
| V1 | Deming, *Out of the Crisis* (1982) | Book | Managing with data, common cause vs. special cause | A |
| V2 | Popper (see I11) | Book | Falsifiability | A |
| V3 | Box, Hunter & Hunter, *Statistics for Experimenters* | Textbook | Controlled experiment design | A |
| V4 | Kohavi, Tang & Xu, *Trustworthy Online Controlled Experiments* (2020) | Book | A/B testing pitfalls | A |
| V5 | Internal: criteria J×E, dual thresholds, death experiments | Internal method | Chapter 07 | B |

---

## 6. AI / LLM-Specific

| # | Material | Type | Where Used | Grade |
|---|---|---|---|---|
| AI1 | Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena* (NeurIPS 2023) | Paper | Biases in model cross-evaluation (position/length/self-preference) | A |
| AI2 | Du et al., *Improving Factuality and Reasoning in Language Models through Multiagent Debate* (2023) | Paper | Multi-model cross-evaluation mechanism | A |
| AI3 | Wang et al., *Self-Consistency Improves Chain of Thought Reasoning* (ICLR 2023) | Paper | Multi-sample consistency ≠ independent verification | A |
| AI4 | Shinn et al., *Reflexion* (2023) | Paper | Boundaries of self-reflection | A |
| AI5 | Dhuliawala et al., *Chain-of-Verification* (2023) | Paper | Post-generation verification | A |
| AI6 | Bai et al., *Constitutional AI* (2022) | Paper | Rule-based critique | A |
| AI7 | Anthropic, *Building Effective Agents* (2024) | Engineering document | Orchestration patterns, tool boundaries | A |
| AI8 | Liu et al., *Lost in the Middle* (2023) | Paper | Long-context position bias | A |
| AI9 | Internal: three-model parallel audit, blind-test reproduction, E-scale | Internal method | Chapters 02/07 | B |

> Correct use of AI1/AI2: **multiple models can reduce single-model bias, but cannot provide independent evidence**. Three sessions of the same model = three copies of one piece of evidence (check the `model` field first).

---

## 7. Community and Tools (Directly Deployable)

| Category | Tool/Material | Purpose |
|---|---|---|
| Static analysis | Semgrep, CodeQL, ESLint, ruff, bandit | Mechanizable defect families |
| Dependencies and supply chain | Dependabot, Renovate, pip-audit, Trivy, Syft (SBOM), cosign | Dependencies, images, signatures |
| Pre-commit | pre-commit, husky, lefthook | "Intercept before action" when no hosting platform is available |
| CI gates | GitHub Actions required checks, GitLab CI rules, branch protection | Mandatory checkpoints |
| Policy as code | OPA / Gatekeeper, Kyverno | Cluster and configuration gates |
| Testing | pytest, Hypothesis (property testing), mutmut / Stryker (mutation testing) | Chapter 07 fixtures and death experiments |
| Observability | OpenTelemetry, Prometheus, Grafana, Loki | Observation surface |
| Postmortem | Google postmortem template, Etsy Debriefing Facilitation Guide | Chapter 08 |
| Architecture | C4 model (Simon Brown), arc42 | Architecture documentation structure |

## 8. Items pending verification (Grade C; must not be cited as fact)

| Item | Status |
|---|---|
| Public paper source for "gate net benefit > regression cost" | We have internal records, but have not done a public search to verify, **so no number is assigned**; the principle itself can be derived from G1–G5 in Chapter 06 |
| Statistics from certain vendors on "N% improvement in code review efficiency" | Second-hand marketing material, methodology unclear, not cited |
| Benchmark scores of specific models on review tasks | Change quickly and tasks are not comparable, not cited |

---

## 9. How to use this list

1. **Read 3 first**: Fagan 1976 (why review must be institutionalized), Heuer 1999 (why the same pair of eyes misses things), Google Code Review Guide (how to put it into daily practice).
2. **Consult standards as needed**: Use ISO 25010 / 29119 / ASVS / SSDF as checklists, not as reading material.
3. **For the AI part, read only the conclusion paragraphs of AI1/AI2**: Knowing "multiple models have biases and do not constitute independent evidence" is enough; the details are not transferable to your scenario.
4. **Review links and versions once a quarter**—standards get revised, papers get overturned, tools get renamed.

---

**Chapter criteria**: The correct way to cite a piece of material is—**to be able to state which specific criterion it supports, and under what conditions it does not hold**. If you cannot state the latter, you have only read the title.
