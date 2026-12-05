# Naming Evaluation Framework — Stage i, Brand: Positioning & Proposition

All names and data in this bundle are fabricated. No real person, company, brand, or client name appears. The registrability dimension is a preliminary desk-check signal only; it is not legal clearance and no filing is performed.

## 1. Purpose

Stage i naming must be selected by rule, not by taste. This framework converts a naming choice into six observable scores with fixed weights and a fixed decision threshold, so any reviewer re-scoring the same candidate reaches the same verdict. One instrument serves every brand and column naming decision in the programme.

## 2. Dimensions, weights and scoring anchors

Scores are restricted to **1, 3, 5**. There are no 2 or 4 scores: a reviewer must choose between an observable failure, an observable partial match, and an observable full match. For every dimension **5 = best, 1 = worst**. For D5 (cross-language risk) **5 = lowest risk**, 1 = highest risk. Anchors are written as observable statements, not adjectives.

| Key | Bid key | Dimension — order wording (EN) | 维度 — order wording (中文) | Weight |
|---|---|---|---|---|
| D1 | positioning_fit | alignment with positioning | 贴合定位 | 25% |
| D2 | readability_memorability | readability and memorability | 好读好记 | 20% |
| D3 | registrability | registrability | 可注册性 | 20% |
| D4 | extensibility | extensibility | 可延展性 | 15% |
| D5 | cross_language_risk | cross-language risk | 跨语言风险 | 10% |
| D6 | association_emotion | associations and emotional resonance | 联想与情绪 | 10% |
| | | **Total** | **合计** | **100%** |

### D1 — alignment with positioning · 25%
| Score | Observable anchor |
|---|---|
| 1 | Name describes only the physical venue or an unrelated concept; no link to connecting industrial resources among member companies. |
| 3 | Name suggests connection or membership, but one sentence of explanation is needed to tie it to resource matching. |
| 5 | Name states or directly evokes the core function of connecting member companies; a first-time reader infers the value proposition without explanation. |

### D2 — readability and memorability · 20%
| Score | Observable anchor |
|---|---|
| 1 | Five or more syllables, mixed scripts, or ambiguous spelling/pronunciation; most reviewers misremember it after one hearing. |
| 3 | Two to four syllables with unambiguous pronunciation; recalled after repetition but not after a single exposure. |
| 5 | One short word or two syllables in each script, unambiguous pronunciation; recalled correctly after one hearing by at least 4 of 5 reviewers. |

### D3 — registrability · 20%
| Score | Observable anchor |
|---|---|
| 1 | Preliminary desk check returns identical or near-identical marks in the same class, or the name is a generic term for the service. |
| 3 | No identical mark found, but the name is descriptive or shares a common root with existing marks; distinctiveness marginal. |
| 5 | Preliminary desk check finds no identical mark in the same class and the name is a coined compound with at least three distinctive elements, not a generic descriptor. |

Desk check = public text search of the exact string plus a same-class mark search. It is a screening signal, not a legal opinion.

### D4 — extensibility · 15%
| Score | Observable anchor |
|---|---|
| 1 | Name is tied to one venue, city, or current service; any extension to a new line requires renaming. |
| 3 | Name extends to most planned sub-brands but needs a qualifier for at least one planned line or region. |
| 5 | Name works unchanged for a sub-brand, a column, the member portal, and a future service line; no venue- or city-specific token. |

### D5 — cross-language risk · 10%
| Score | Observable anchor |
|---|---|
| 1 | Offensive, ridiculing, or strongly misleading meaning in any target language, or romanisation collides with an unrelated negative term. |
| 3 | No offensive meaning, but romanisation varies across language groups or one language carries a weak/ambiguous association that requires careful copy. |
| 5 | No negative or absurd meaning in the target languages; romanisation is stable and stress is predictable across language groups. |

### D6 — associations and emotional resonance · 10%
| Score | Observable anchor |
|---|---|
| 1 | Blind association test produces exclusion, hierarchy, or staleness; spontaneous imagery conflicts with an open resource platform. |
| 3 | Neutral-to-positive associations; imagery is generic (network, space) and copy is needed to carry the emotional tone. |
| 5 | Blind association test produces unprompted positive, on-brand imagery (collaboration, opportunity) from reviewers. |

## 3. Scoring and decision rule

For candidate c with scores s(D1)..s(D6) and weights w(D1)..w(D6):

```
weighted_total = ROUND( SUMPRODUCT(weights_row, scores_row), 2 )
```

Decision, evaluated in this order:

1. Any score blank → `BLOCKED` (fail-closed; an incomplete ballot never decides).
2. Any score = 1 → `reject` regardless of total (a fatal dimension cannot be averaged away).
3. total >= 3.50 → `adopt`
4. 3.00 <= total < 3.50 → `review`
5. total < 3.00 → `reject`

The sheet applies data validation restricting every score cell to integers 1–5. A guard cell asserts `SUM(weights)=100%` and displays `FAIL` on drift. Scores are entered once; totals and verdicts are computed by the sheet and are never typed by hand.

## 4. Reuse procedure

1. Write a candidate id in the next free `candidate_id` cell on the `Scorecard` sheet.
2. Enter six scores (integers 1, 3, or 5) in `score_D1`..`score_D6` for that row.
3. Read `weighted_total` and `verdict`; both update immediately.
4. Check the weights guard cell reads `OK` before using any result.
5. Record a one-line justification per score in `demos.md` (or the team's review log) so the ballot is auditable.
