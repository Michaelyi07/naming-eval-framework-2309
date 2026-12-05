# -*- coding: utf-8 -*-
"""Build naming_scorecard.xlsx — live SUMPRODUCT, integer 1-5 validation, verdict IF, weights guard.

Run with:  python build_scorecard.py
Produces:  naming_scorecard.xlsx in the same directory.
"""
from __future__ import annotations

import sys
from pathlib import Path

try:
    import xlsxwriter
except ImportError as e:
    raise SystemExit("xlsxwriter required: pip install xlsxwriter") from e

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "naming_scorecard.xlsx"

# Must mirror framework.md §2 and demos.md ballot table.
DIMS = [
    ("D1", "positioning_fit", 0.25),
    ("D2", "readability_memorability", 0.20),
    ("D3", "registrability", 0.20),
    ("D4", "extensibility", 0.15),
    ("D5", "cross_language_risk", 0.10),
    ("D6", "association_emotion", 0.10),
]
DEMOS = [
    ("DEMO-001", "descriptive", [3, 5, 1, 3, 5, 3]),
    ("DEMO-002", "evocative", [3, 3, 3, 5, 3, 5]),
    ("DEMO-003", "hybrid (borderline)", [3, 3, 3, 3, 5, 3]),
]


def verdict(total: float, scores: list[int]) -> str:
    if any(s in (None, "") for s in scores):
        return "BLOCKED"
    if 1 in scores:
        return "reject"
    if total >= 3.5:
        return "adopt"
    if total >= 3.0:
        return "review"
    return "reject"


def main() -> None:
    wb = xlsxwriter.Workbook(str(OUT))
    ws = wb.add_worksheet("Scorecard")
    ws.freeze_panes(2, 1)

    fmt = {
        "title": wb.add_format({"bold": True, "font_size": 13}),
        "lbl": wb.add_format({"bold": True, "bg_color": "#1F4E78", "font_color": "white", "border": 1}),
        "w": wb.add_format({"num_format": "0%", "border": 1}),
        "hdr": wb.add_format({"bold": True, "bg_color": "#2E75B6", "font_color": "white", "border": 1, "text_wrap": True}),
        "cell": wb.add_format({"border": 1, "align": "center"}),
        "score": wb.add_format({"border": 1, "align": "center", "bg_color": "#FFF2CC"}),
        "num": wb.add_format({"border": 1, "align": "center", "num_format": "0.00"}),
        "ok": wb.add_format({"bold": True, "font_color": "#006100", "bg_color": "#C6EFCE", "border": 1}),
        "bad": wb.add_format({"bold": True, "font_color": "#9C0006", "bg_color": "#FFC7CE", "border": 1}),
        "note": wb.add_format({"italic": True, "font_color": "#595959"}),
    }

    ws.write(0, 0, "Naming evaluation scorecard", fmt["title"])
    ws.write(1, 0, "Weights", fmt["lbl"])
    for j, (dim, bid_key, w) in enumerate(DIMS, start=1):
        ws.write(1, j, w, fmt["w"])
        # proposal verbatim column name = score_D1..score_D6; bid key on line 2
        ws.write(2, j, f"score_{dim}\n{bid_key}", fmt["hdr"])
    ws.write(1, 7, "SUM", fmt["lbl"])
    ws.write_formula(1, 8, "=ROUND(SUM(B2:G2)*100,2)", fmt["num"], 100.0)
    ws.write(1, 9, "guard", fmt["lbl"])
    # guard: weights must total 100%; cached "OK" for anonymous readers.
    ws.write_formula(1, 10, '=IF(ROUND(SUM(B2:G2)*100,2)=100,"OK","FAIL")', fmt["ok"], "OK")

    ws.write(2, 0, "candidate_id", fmt["hdr"])
    ws.write(2, 7, "weighted_total", fmt["hdr"])
    ws.write(2, 8, "verdict", fmt["hdr"])
    ws.write(2, 9, "type", fmt["hdr"])

    # Validation range extends to 1-based row 102 for reuse; blank rows are not pre-filled.
    # data rows start at 0-based index 3 => 1-based row 4 (header at 1-based row 3)
    data_start = 3
    demo_scores: list[list[int]] = []
    for n, (cid, ctype, scores) in enumerate(DEMOS):
        r = data_start + n
        ws.write(r, 0, cid, fmt["cell"])
        for j, s in enumerate(scores):
            ws.write_number(r, 1 + j, s, fmt["score"])
        total = round(sum(w * s for (_, _, w), s in zip(DIMS, scores)), 2)
        vd = verdict(total, scores)
        demo_scores.append(scores)
        # live formula; cached value equals an independent Python computation
        ws.write_formula(
            r, 7,
            f"=ROUND(SUMPRODUCT($B$2:$G$2,B{r+1}:G{r+1}),2)",
            fmt["num"], total,
        )
        # nested IF: blank -> BLOCKED; any dim=1 -> reject; then thresholds
        score_cells = ",".join(f"{chr(66+j)}{r+1}" for j in range(6))
        # Each cell needs its own ="": OR(B4,C4,...,G4="") coerces non-zero
        # numbers to TRUE and would make every verdict BLOCKED on recalc.
        blank_checks = ",".join(f'{chr(66+j)}{r+1}=""' for j in range(6))
        vf = (
            f'=IF(OR({blank_checks}),"BLOCKED",'
            f'IF(MIN({score_cells})=1,"reject",'
            f'IF(H{r+1}>=3.5,"adopt",IF(H{r+1}>=3,"review","reject"))))'
        )
        ws.write_formula(r, 8, vf, fmt["cell"], vd)
        ws.write(r, 9, ctype, fmt["cell"])

    ws.data_validation(
        data_start, 1, 101, 6,
        {
            "validate": "integer",
            "criteria": "between",
            "minimum": 1,
            "maximum": 5,
            "input_title": "Score 1 / 3 / 5",
            "input_message": "Only integer 1, 3 or 5 is valid (anchors are defined at these points).",
            "error_title": "Invalid score",
            "error_message": "Scoring anchors exist only at 1, 3 and 5. Enter 1, 3 or 5.",
            "error_type": "stop",
        },
    )
    ws.write(104, 0, "Scores: 1 / 3 / 5 only. Any dim=1 caps verdict at reject; blank score -> BLOCKED.", fmt["note"])
    ws.write(105, 0, "weighted_total = ROUND(SUMPRODUCT($B$2:$G$2, B{r}:G{r}), 2). Guard cell K2 must read OK.", fmt["note"])

    # Framework sheet: verbatim dimension-name triple + anchors (text, no hidden data).
    fs = wb.add_worksheet("Framework")
    fs.write(0, 0, "Dimension", fmt["lbl"])
    fs.write(0, 1, "Key", fmt["lbl"])
    fs.write(0, 2, "Order wording (EN)", fmt["lbl"])
    fs.write(0, 3, "订单原文（中文）", fmt["lbl"])
    fs.write(0, 4, "Weight", fmt["lbl"])
    fs.write(0, 5, "Anchor 1", fmt["lbl"])
    fs.write(0, 6, "Anchor 3", fmt["lbl"])
    fs.write(0, 7, "Anchor 5", fmt["lbl"])
    anchors = {
        "D1": (
            "alignment with positioning", "贴合定位",
            "Describes only the physical venue or an unrelated concept; no link to connecting member companies.",
            "Suggests connection or membership; one sentence needed to tie it to resource matching.",
            "States or directly evokes connecting member companies; value proposition inferred without explanation.",
        ),
        "D2": (
            "readability and memorability", "好读好记",
            "Five+ syllables, mixed scripts, or ambiguous pronunciation; most reviewers misremember after one hearing.",
            "Two to four syllables, unambiguous; recalled after repetition but not a single exposure.",
            "One short word or two syllables; recalled after one hearing by at least 4 of 5 reviewers.",
        ),
        "D3": (
            "registrability", "可注册性",
            "Desk check returns identical/near-identical marks in same class, or name is a generic service term.",
            "No identical mark, but descriptive or a common root with existing marks; marginal distinctiveness.",
            "No identical mark in same class; coined compound with 3+ distinctive elements, not a generic descriptor.",
        ),
        "D4": (
            "extensibility", "可延展性",
            "Tied to one venue/city/current service; extension requires renaming.",
            "Extends to most sub-brands but needs a qualifier for one planned line or region.",
            "Works unchanged for sub-brand, column, member portal and future line; no venue/city token.",
        ),
        "D5": (
            "cross-language risk", "跨语言风险",
            "Offensive/ridiculing/strongly misleading meaning in any target language, or negative romanisation collision.",
            "No offensive meaning, but romanisation varies or one language has a weak/ambiguous association.",
            "No negative or absurd meaning; romanisation stable and stress predictable across language groups.",
        ),
        "D6": (
            "associations and emotional resonance", "联想与情绪",
            "Blind test gives exclusion/hierarchy/staleness; imagery conflicts with an open platform.",
            "Neutral-to-positive; imagery generic (network, space) and copy must carry the tone.",
            "Blind test gives unprompted positive on-brand imagery (collaboration, opportunity).",
        ),
    }
    for n, (key, name, w) in enumerate(DIMS, start=1):
        en, zh, a1, a3, a5 = anchors[key]
        fs.write(n, 0, key, fmt["cell"])
        fs.write(n, 1, name, fmt["cell"])
        fs.write(n, 2, en, fmt["cell"])
        fs.write(n, 3, zh, fmt["cell"])
        fs.write_number(n, 4, w, fmt["w"])
        fs.write(n, 5, a1, fmt["cell"])
        fs.write(n, 6, a3, fmt["cell"])
        fs.write(n, 7, a5, fmt["cell"])
    fs.write(7, 0, "TOTAL", fmt["lbl"])
    fs.write_formula(7, 4, "=ROUND(SUM(E2:E7)*100,2)", fmt["num"], 100.0)
    fs.set_column(0, 1, 24)
    fs.set_column(2, 3, 34)
    fs.set_column(4, 4, 10)
    fs.set_column(5, 7, 72)

    ws.set_column(0, 0, 16)
    ws.set_column(1, 6, 22)
    ws.set_column(7, 9, 16)
    wb.close()
    print(f"wrote {OUT}")
    print("weights_sum", sum(w for _, _, w in DIMS))
    for (cid, _, _), scores in zip(DEMOS, demo_scores):
        total = round(sum(w * s for (_, _, w), s in zip(DIMS, scores)), 2)
        print(cid, "scores", scores, "total", total, "verdict", verdict(total, scores))


if __name__ == "__main__":
    main()
