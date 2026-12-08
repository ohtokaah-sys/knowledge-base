# Contribution Guidelines

Corrections, gap-filling, and counterexamples are welcome. The value of this handbook rests entirely on whether its criteria can be recomputed, so the bar for contribution is not "well written" but "verifiable."

## First determine which category your change falls into

| Type | Example | What is needed |
|---|---|---|
| Factual error | Interval totals are wrong, a reference points to a nonexistent section, a definition points to the wrong place | A reproducible command or the location of the original line |
| Gap | A class of failure has no corresponding criterion, a chapter is missing a template | A real failure case that actually occurred (anonymized) |
| Criterion change | Changing severity semantics, changing convergence conditions, adding a hard gate | Open an issue first explaining "under what scenario the old criterion fails," reach agreement, then change |
| Wording and formatting | Typos, misaligned tables | Submit directly, no discussion needed |

Criterion changes do not accept "I think this is better." Either provide a counterexample or provide comparison results under both formulations.

## Self-check before submitting

Run the following in sequence from the package root; both steps must pass:

```
python3 tools/gen_tables.py . --check
python3 tools/doc_consistency_check.py .
```

After changing any registry table (numbering families, check items, table of contents), do not hand-edit the rendered tables; change the source and rerun:

```
python3 tools/gen_tables.py . --emit
```

Use the single entry point for packaging; do not tar by hand:

```
python3 tools/pack_deliverable.py .
```

On machines without bash, use the command above; when bash is available, use the shell version in the same directory, in the same order.

## Change discipline

- One fact is allowed only one source. If you find the same number or the same definition written in two places, merge first, then change.
- New numbering must first be declared in the registry table with its family and range; otherwise the consistency check will flag it.
- New documents must be registered in the table of contents; process and archival content does not enter the main reading line and is not shipped with the package.
- Do not loosen criteria just to make checks pass. When a check is red, first determine whether the document is wrong or the criterion is wrong, write down the reasoning, then act.
- Commit messages state "what changed + why," not "optimize" or "fix several issues."

## Contributions that are not accepted

- Examples containing real organization names, intranet addresses, personal names, or credentials.
- Pasting external review conversation logs verbatim. Conclusions may enter the main text; the process does not.
- Sections that only add length without adding criteria.
- Claims of effectiveness without recomputable evidence.

## How review proceeds

Changes are first self-reviewed (formal aspects: grammar, tables, fences, registry tables), then sent for heterogeneous review (the reviewer does not look at your conclusions, only at the material). Both sides must pass before merging. Chapters 02 and 03 describe the specific practices; follow them directly.
