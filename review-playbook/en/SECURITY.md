# Security Notes

## Nature of This Material

This package is a methods and criteria document, accompanied by read-only self-check scripts. The scripts use only the Python standard library, do not access the network, do not read credentials from environment variables, and do not write to paths outside the package (the packaging script writes to the directory containing the package; this is its only write operation).

Therefore, "security vulnerability" in this package generally refers to two categories:

- Practices described in the documentation that would introduce risk in real systems (e.g., recommending that keys be written into configuration files, recommending that validation be disabled).
- Self-check script behavior that does not match its description (e.g., covertly initiating network requests, reading files outside the package, executing external commands).

## How to Report

Please do not open a public issue. Use the repository's private reporting channel (the private vulnerability report on the Security page), or send a private message via the contact information left by the maintainer; if neither is available, first open an issue that says only "private channel needed," without details.

Reports should include: the files and lines involved, how to reproduce, and the scope of impact as you assess it. Exploit code is not required.

## Handling Policy

- Issues that would change a criteria conclusion (e.g., a checker judging a failure as a pass): fix first, and record the root cause in the revision log after fixing.
- Documentation recommendations that are themselves risky: handle according to the three-way triage of "valid / false positive / deferred"; deferred items must state their trigger conditions.
- No response time commitment is made, nor is any fix version number committed to. This is individually maintained open-source material, not a commercial support product.
- No security guarantee is provided: this package does not constitute any compliance conclusion, certification basis, or security assessment report.

## Out of Scope

- Defects arising after readers modify their own systems according to this handbook are not security issues of this package.
- The availability and correctness of external literature and links cited in Chapter 09 are annotated by evidence grade, with no commitment to real-time maintenance.
- If blank examples in the template are filled with real data and subsequently leaked, responsibility lies with the user.
