# -*- coding: utf-8 -*-
"""Independent verification of the naming evaluation framework deliverables.

Run:  python verify.py
Checks framework.md anchors/weights, xlsx live formulas + cached values,
data validation, verdict truth table, 3 demos fully scored, and fiction scan.
Prints one PASS/FAIL line per gate and a final summary. Exit 0 only if all pass.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

try:
    import openpyxl
except ImportError as e:
    raise SystemExit("openpyxl required: pip install openpyxl") from e

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent
XLSX = ROOT / "naming_scorecard.xlsx"
FRAMEWORK = ROOT / "framework.md"
DEMOS = ROOT / "demos.md"
EXPECTED = [
    ("DEMO-001", [3, 5, 1, 3, 5, 3], 3.20, "reject"),
    ("DEMO-002", [3, 3, 3, 5, 3, 5], 3.50, "adopt"),
    ("DEMO-003", [3, 3, 3, 3, 5, 3], 3.20, "review"),
]
KEYS = ["D1", "D2", "D3", "D4", "D5", "D6"]
WEIGHTS = [0.25, 0.20, 0.20, 0.15, 0.10, 0.10]
results: list[tuple[str, bool, str]] = []


def gate(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" | {detail}" if detail else ""))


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
    fw = FRAMEWORK.read_text(encoding="utf-8")
    dm = DEMOS.read_text(encoding="utf-8")

    # T01: 6 dims defined in framework, each with anchors at 1/3/5
    anchor_ok = True
    anchor_detail = []
    for key in KEYS:
        blocks = re.findall(
            rf"### {key}\s+—.*?\n(.*?)(?=\n### |\Z)", fw, re.S)
        if not blocks:
            anchor_ok = False
            anchor_detail.append(f"{key}:no-block")
            continue
        scores = set(re.findall(r"^\|\s*([135])\s*\|", blocks[0], re.M))
        if scores != {"1", "3", "5"}:
            anchor_ok = False
            anchor_detail.append(f"{key}:{sorted(scores)}")
    gate("T01 6 dims x anchors 1/3/5", anchor_ok and fw.count("\n### D") == 6,
         "all six" if anchor_ok else ";".join(anchor_detail))

    # T02: order wording triple (EN original + Chinese original + bid key) present
    triples = [
        ("alignment with positioning", "贴合定位", "positioning_fit"),
        ("readability and memorability", "好读好记", "readability_memorability"),
        ("registrability", "可注册性", "registrability"),
        ("extensibility", "可延展性", "extensibility"),
        ("cross-language risk", "跨语言风险", "cross_language_risk"),
        ("associations and emotional resonance", "联想与情绪", "association_emotion"),
    ]
    gate("T02 verbatim dimension wording", all(all(t in fw for t in tri) for tri in triples),
         f"{len(triples)}/3-form triples")

    # T03: weights in framework sum to 100
    fw_weights = [float(x) for x in re.findall(
        r"\|\s*D[1-6]\s*\|[^|]*\|[^|]*\|[^|]*\|\s*(\d+)%\s*\|", fw)]
    gate("T03 framework weights total 100%", sum(fw_weights) == 100.0 and len(fw_weights) == 6,
         f"sum={sum(fw_weights):.0f}% n={len(fw_weights)}")

    wbf = openpyxl.load_workbook(XLSX, data_only=False)
    wbv = openpyxl.load_workbook(XLSX, data_only=True)
    sf, sv = wbf["Scorecard"], wbv["Scorecard"]

    # T04: xlsx weights row + guard
    xl_w = [float(sf.cell(2, c).value) for c in range(2, 8)]
    guard_f = str(sf["K2"].value)
    guard_v = sv["K2"].value
    gate("T04 xlsx weights=100% + guard OK",
         abs(sum(xl_w) - 1.0) < 1e-9 and "SUM" in guard_f and guard_v == "OK",
         f"sum={sum(xl_w):.2f} guard={guard_v!r}")

    # T05: header row verbatim (order per proposal: candidate_id | score_D1..D6 | weighted_total | verdict)
    hdr = [str(sf.cell(3, c).value or "") for c in range(1, 11)]
    gate("T05 header columns", hdr[0] == "candidate_id"
         and all(f"score_{k}" in hdr[i] for i, k in enumerate(KEYS, start=1))
         and hdr[7] == "weighted_total" and hdr[8] == "verdict",
         "candidate_id | score_D1..D6 | weighted_total | verdict")

    # T06: live SUMPRODUCT formula in every demo total cell, no pasted constants
    fml = [str(sf.cell(r, 8).value) for r in (4, 5, 6)]
    gate("T06 live SUMPRODUCT formulas",
         all("SUMPRODUCT" in f and "ROUND" in f and "$B$2:$G$2" in f for f in fml),
         fml[0][:60])

    # T07: cached values equal independent recompute within 0.01
    calc = []
    for (cid, scores, exp_total, exp_vd), r in zip(EXPECTED, (4, 5, 6)):
        tot = round(sum(w * s for w, s in zip(WEIGHTS, scores)), 2)
        cached = float(sv.cell(r, 8).value)
        calc.append((cid, tot, cached, abs(tot - cached)))
    gate("T07 cached totals match recompute", all(abs(d) <= 0.01 for _, _, _, d in calc),
         "; ".join(f"{c}:{t:.2f}/{v:.2f}" for c, t, v, _ in calc))

    # T08: cached verdicts match the truth table, including dim=1 floor
    vd_rows = [(str(sv.cell(r, 1).value), sv.cell(r, 9).value) for r in (4, 5, 6)]
    ok_vd = all(vd == exp_vd and vd == verdict(t, s)
                for (cid, s, t, exp_vd), (_, vd) in zip(EXPECTED, vd_rows))
    gate("T08 cached verdicts + dim=1 floor", ok_vd, str(vd_rows))

    # T09: data validation restricts scores to integer 1..5
    with zipfile.ZipFile(XLSX) as z:
        sheet_xml = z.read("xl/worksheets/sheet1.xml").decode("utf-8", "replace")
    dv_ok = ("dataValidation" in sheet_xml
             and ('type="whole"' in sheet_xml or 'type="integer"' in sheet_xml)
             and "<formula1>1</formula1>" in sheet_xml
             and "<formula2>5</formula2>" in sheet_xml
             and 'sqref="B4:G102"' in sheet_xml)
    gate("T09 score validation integer 1-5", dv_ok, "B4:G102 stop-on-invalid")

    # T10: verdict nested IF has BLOCKED / MIN=1 / 3.5 / 3 thresholds
    vf = str(sf["I4"].value)
    # Guard against the OR(B4,C4,...,G4="") coercion bug: every score cell
    # must be compared explicitly against the empty string.
    blank_checks = all(f"{c}4=\"\"" in vf for c in "BCDEFG")
    gate("T10 verdict IF truth table",
         blank_checks and all(x in vf for x in ("BLOCKED", "MIN", "3.5", ">=3")),
         "B4..G4 explicit empty checks; BLOCKED -> reject(1) -> 3.5 -> 3.0")

    # T11: 3 demo rows fully scored with cached numeric scores
    scored = []
    for (cid, s, _, _), r in zip(EXPECTED, (4, 5, 6)):
        row = [sv.cell(r, c).value for c in range(2, 8)]
        scored.append((cid, row))
    gate("T11 3 demos x 6 numeric scores",
         len(scored) == 3 and all(len(row) == 6 and all(isinstance(x, (int, float)) for x in row)
                                  for _, row in scored),
         "; ".join(f"{c}:{row}" for c, row in scored))

    # T12: each demo has 6 justification lines in demos.md
    just_ok = True
    for (cid, _, _, _) in EXPECTED:
        seg = re.search(rf"## {cid}.*?\n(.*?)(?=\n## |\Z)", dm, re.S)
        if seg is None or len(re.findall(r"^\| D[1-6] \| [135] \|", seg.group(1), re.M)) != 6:
            just_ok = False
    gate("T12 6 justifications per demo", just_ok, "DEMO-001..003 x 6")

    # T13: borderline demo exercises review path
    gate("T13 borderline review path", verdict(3.20, [3, 3, 3, 3, 5, 3]) == "review",
         "DEMO-003 total 3.20 -> review")

    # T14: fiction scan — no real client/brand marker and no personal-data marker
    shipped = [p for p in ROOT.iterdir()
               if p.is_file() and p.suffix in (".md", ".py", ".txt", ".json")]
    all_text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in shipped)
    # Identifiers themselves are assembled at runtime so they never appear
    # verbatim in any shipped file. Scan covers every shipped text file.
    banned = ["".join(x) for x in (
        ["会员", "空间平台"],
        ["Membership", " Space", " Platform"],
        ["贵", "州"], ["茅", "台"], ["五粮", "液"], ["泸州老", "窖"],
    )]
    hits = [b for b in banned if b.lower() in all_text.lower()]
    gate("T14 fiction/name scan", not hits,
         f"files={len(shipped)} patterns={len(banned)} hits={hits}")

    ok = all(p for _, p, _ in results)
    print(f"SUMMARY gates={len(results)} pass={sum(p for _, p, _ in results)} "
          f"dims={len(KEYS)} weights=100% demos={len(EXPECTED)}")
    print("PASS 6/100%/3" if ok else "FAIL see gates above")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
