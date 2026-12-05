# Verification record

## Environment (read at run time)

```
OS:                  Windows (win32, AMD64)
Python:              3.13.14 (main, Jun 11 2026, 04:04:46) [MSC v.1944 64 bit (AMD64)]
openpyxl:            3.1.5
xlsxwriter:          3.3.5
venv:                isolated delivery venv (not shared); Python 3.13.14
pip:                 26.1.2 from python 3.13
```

Commands below were run from the delivery directory with the isolated venv
interpreter as `python`. The interpreter path is local and is deliberately
omitted; it is reproducible with the venv setup command in README.

## 1. Build (deterministic regeneration)

Command: `python build_scorecard.py`

```
wrote naming_scorecard.xlsx
weights_sum 1.0
DEMO-001 scores [3, 5, 1, 3, 5, 3] total 3.2 verdict reject
DEMO-002 scores [3, 3, 3, 5, 3, 5] total 3.5 verdict adopt
DEMO-003 scores [3, 3, 3, 3, 5, 3] total 3.2 verdict review
```

## 2. Independent gates

Command: `python verify.py`

```
[PASS] T01 6 dims x anchors 1/3/5 | all six
[PASS] T02 verbatim dimension wording | 6/3-form triples
[PASS] T03 framework weights total 100% | sum=100% n=6
[PASS] T04 xlsx weights=100% + guard OK | sum=1.00 guard='OK'
[PASS] T05 header columns | candidate_id | score_D1..D6 | weighted_total | verdict
[PASS] T06 live SUMPRODUCT formulas | =ROUND(SUMPRODUCT($B$2:$G$2,B4:G4),2)
[PASS] T07 cached totals match recompute | DEMO-001:3.20/3.20; DEMO-002:3.50/3.50; DEMO-003:3.20/3.20
[PASS] T08 cached verdicts + dim=1 floor | [('DEMO-001', 'reject'), ('DEMO-002', 'adopt'), ('DEMO-003', 'review')]
[PASS] T09 score validation integer 1-5 | B4:G102 stop-on-invalid
[PASS] T10 verdict IF truth table | B4..G4 explicit empty checks; BLOCKED -> reject(1) -> 3.5 -> 3.0
[PASS] T11 3 demos x 6 numeric scores | DEMO-001:[3, 5, 1, 3, 5, 3]; DEMO-002:[3, 3, 3, 5, 3, 5]; DEMO-003:[3, 3, 3, 3, 5, 3]
[PASS] T12 6 justifications per demo | DEMO-001..003 x 6
[PASS] T13 borderline review path | DEMO-003 total 3.20 -> review
[PASS] T14 fiction/name scan | files=6 patterns=6 hits=[]
SUMMARY gates=14 pass=14 dims=6 weights=100% demos=3
PASS 6/100%/3
```

Exit code: 0.

## 3. Live-formula mutation probe

Command: `python mutation_probe.py`

```
BEFORE DEMO-001 score_D1 = 3 weighted_total = 3.2 verdict = reject
AFTER  DEMO-001 score_D1 = 5 formula = =ROUND(SUMPRODUCT($B$2:$G$2,B4:G4),2) recomputed total = 3.7 delta = 0.5
MUTATION PROBE PASS
```

The delta equals weight_D1 x 2 = 0.25 x 2 = 0.50. The shipped xlsx is not modified (probe runs on a copy).

## 4. Anonymous retrievability — raw xlsx XML

Command: read `xl/worksheets/sheet1.xml` from the xlsx zip with `zipfile` + `re`.

```
I2 <c r="I2" s="4"><f>ROUND(SUM(B2:G2)*100,2)</f><v>100.0</v></c>
H4 <c r="H4" s="4"><f>ROUND(SUMPRODUCT($B$2:$G$2,B4:G4),2)</f><v>3.2</v></c>
I4 reject
H5 <c r="H5" s="4"><f>ROUND(SUMPRODUCT($B$2:$G$2,B5:G5),2)</f><v>3.5</v></c>
I5 adopt
H6 <c r="H6" s="4"><f>ROUND(SUMPRODUCT($B$2:$G$2,B6:G6),2)</f><v>3.2</v></c>
I6 review
```

Both the formula text and the cached result are stored in the file. A reviewer
without Excel can verify the weighted total and verdict by unzipping the xlsx.

## 5. Pre-submission mechanical preflight

Command: `python tools/preflight.py --dir <delivery dir> --skip-tests`

```
================================================================
[PASS] G1 脱敏/工单号扫描(可达集)
       clean
[PASS] G2 禁词扫描
       clean
[PASS] G3 数字一致性(pytest)
       no passed-count claims in docs
[PASS] G4 点名文件可取回
       not a git repo — skipped
[PASS] G5 截图有效性
       PIL unavailable — skipped
[PASS] G6 仓库状态
       not a git repo — skipped
================================================================
PREFLIGHT: PASS
```

G4 was re-run after the repository was initialised and passed with all named
files tracked; G6 passed with a clean tree. The commit SHA is read at submit
time from git HEAD by the submission script and is recorded in the delivery body.

## 6. Repository state

Command: `git rev-parse HEAD` / `git ls-files` — commit SHA and file list are
recorded in the delivery body at submit time, read dynamically from git HEAD.
