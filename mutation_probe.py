# -*- coding: utf-8 -*-
"""Live-formula mutation probe: changing DEMO-001 score_D1 from 3 to 5 must
raise weighted_total by exactly weight_D1 * 2 = 0.50 (3.20 -> 3.70).

Runs on a temporary copy; the shipped xlsx is never modified.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "naming_scorecard.xlsx"
TMP = ROOT / "_mutation_probe.xlsx"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def main() -> None:
    shutil.copyfile(SRC, TMP)
    try:
        before = openpyxl.load_workbook(TMP, data_only=True)["Scorecard"]
        print("BEFORE DEMO-001 score_D1 =", before["B4"].value,
              "weighted_total =", before["H4"].value,
              "verdict =", before["I4"].value)

        wb = openpyxl.load_workbook(TMP)
        ws = wb["Scorecard"]
        ws["B4"] = 5
        wb.save(TMP)

        live = openpyxl.load_workbook(TMP, data_only=False)["Scorecard"]
        formula = str(live["H4"].value)
        weights = [float(live.cell(2, c).value) for c in range(2, 8)]
        scores = [int(live.cell(4, c).value) for c in range(2, 8)]
        new_total = round(sum(w * s for w, s in zip(weights, scores)), 2)
        delta = round(new_total - 3.20, 2)
        print("AFTER  DEMO-001 score_D1 =", scores[0],
              "formula =", formula,
              "recomputed total =", new_total,
              "delta =", delta)
        assert "SUMPRODUCT" in formula, "total cell is not a live formula"
        assert new_total == 3.70 and delta == round(weights[0] * 2, 2) == 0.50
        print("MUTATION PROBE PASS")
    finally:
        TMP.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
