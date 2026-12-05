# Naming Evaluation Framework & Scoring Sheet

Deliverables for the brand/column naming evaluation ticket (Stage i, Brand: Positioning & Proposition).

## Files

| File | Purpose |
|---|---|
| `framework.md` | Evaluation framework: 6 dimensions, 1/3/5 observable anchors, weights summing to 100%, decision rule. |
| `naming_scorecard.xlsx` | Reusable scoring sheet. Live `SUMPRODUCT` totals, integer 1–5 validation, nested-IF verdicts, weights guard cell. |
| `demos.md` | Three fully scored fictional demonstration names with one justification per score. |
| `build_scorecard.py` | Regenerates the xlsx from the constants that mirror `framework.md` §2 and `demos.md`. |
| `verify.py` | 14 independent gates: anchors, weights, live formulas, cached values, validation, verdict truth table, demos, fiction scan. |
| `mutation_probe.py` | Proves the total cell is live: changing DEMO-001 D1 3→5 lifts the total by exactly 0.50. |
| `VERIFICATION.md` | Real command outputs with environment and versions. |

## Run and test

```bash
python -m venv .venv && .venv/Scripts/python -m pip install openpyxl==3.1.5 xlsxwriter==3.3.5
python build_scorecard.py     # rebuild xlsx (deterministic)
python verify.py              # 14 gates -> PASS 6/100%/3, exit 0
python mutation_probe.py      # live-formula delta check
```

Tested on Python 3.13.14 / openpyxl 3.1.5 / xlsxwriter 3.3.5 / Windows (see `VERIFICATION.md`).

## Scoring sheet guide

1. Weights live in `Scorecard!B2:G2`; guard cell `K2` reads `OK` only when they sum to 100%.
2. Enter a candidate id and six scores on a free row. Cell validation accepts integers 1–5 as an input guard; the framework defines anchors only at 1, 3 and 5, so reviewers should use those three points.
3. `weighted_total` = `ROUND(SUMPRODUCT($B$2:$G$2, B{r}:G{r}), 2)`. Verdict rule: blank → `BLOCKED`; any dim = 1 → `reject`; ≥3.50 → `adopt`; 3.00–3.49 → `review`; <3.00 → `reject`.
4. `Framework` sheet carries the verbatim dimension wording (English from the brief, Chinese from the original order, and the bid keys) plus all three anchors per dimension.

## Scope note

Registrability uses a preliminary public-text desk check only — no trademark search filing, no legal opinion. All names in this bundle are fabricated; no real person, company, or client identifier is present. No integration with other tickets: evaluation inputs are entered directly into the sheet; there are no external interfaces or stubs to configure.
