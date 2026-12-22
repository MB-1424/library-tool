# S-12 rescore report: s12-rescore-20261222T103452Z

Indicative only (ds@v1 with its defects flagged; D-31: no gate, no model choice). Seed 20261116; spent $0.0000; stopped: no.
Rescored without a call from the stored run s37-full-20261117T054335Z.

## Metadata (field_strict@v2, field_lenient@v1 on the scored fields; lenient per field)

| Setup | Variant | Runs | Field-runs | Strict | Lenient | Critical | Edits | title | author | supervisors | year | college | department | language |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| metadata opus low | title page alone | 45 | 285 | 237/285 (83%) | 261/285 (92%) | 3 | 549 | 33/42 | 39/42 | 39/39 | 33/36 | 36/39 | 36/42 | 45/45 |
| metadata opus low | title page and cover | 45 | 285 | 237/285 (83%) | 261/285 (92%) | 3 | 482 | 33/42 | 39/42 | 39/39 | 33/36 | 36/39 | 36/42 | 45/45 |
| metadata opus medium | title page alone | 45 | 285 | 237/285 (83%) | 261/285 (92%) | 3 | 549 | 33/42 | 39/42 | 39/39 | 33/36 | 36/39 | 36/42 | 45/45 |
| metadata opus medium | title page and cover | 45 | 285 | 237/285 (83%) | 261/285 (92%) | 3 | 480 | 33/42 | 39/42 | 39/39 | 33/36 | 36/39 | 36/42 | 45/45 |
| metadata sonnet high | title page alone | 45 | 285 | 237/285 (83%) | 261/285 (92%) | 3 | 549 | 33/42 | 39/42 | 39/39 | 33/36 | 36/39 | 36/42 | 45/45 |
| metadata sonnet high | title page and cover | 45 | 285 | 237/285 (83%) | 261/285 (92%) | 3 | 480 | 33/42 | 39/42 | 39/39 | 33/36 | 36/39 | 36/42 | 45/45 |
| metadata sonnet low | title page alone | 45 | 285 | 237/285 (83%) | 261/285 (92%) | 3 | 549 | 33/42 | 39/42 | 39/39 | 33/36 | 36/39 | 36/42 | 45/45 |
| metadata sonnet low | title page and cover | 45 | 285 | 237/285 (83%) | 263/285 (92%) | 3 | 430 | 35/42 | 39/42 | 39/39 | 33/36 | 36/39 | 36/42 | 45/45 |
| metadata sonnet medium | title page alone | 45 | 285 | 237/285 (83%) | 261/285 (92%) | 3 | 549 | 33/42 | 39/42 | 39/39 | 33/36 | 36/39 | 36/42 | 45/45 |
| metadata sonnet medium | title page and cover | 45 | 285 | 237/285 (83%) | 261/285 (92%) | 3 | 480 | 33/42 | 39/42 | 39/39 | 33/36 | 36/39 | 36/42 | 45/45 |

## Abstract (abstract_acc@v2 pooled, longest_deletion_run@v2, word_recall@v2; §3.4's catastrophic page-runs)

| Setup | Runs | Page-runs | Pooled | Lowest | Longest deletion | Word recall | Catastrophic | Edits per Arabic page | Keywords invented |
|---|---|---|---|---|---|---|---|---|---|
| abstract opus high | 36 | 36 | 98.8% | 94.6% | 6 | 97.3% | 3 (looped 3) | 30 | 0 |
| abstract opus low | 36 | 36 | 98.8% | 94.6% | 6 | 97.4% | 3 (looped 3) | 30 | 0 |
| abstract opus medium | 36 | 36 | 98.8% | 94.6% | 6 | 97.3% | 3 (looped 3) | 30 | 0 |
| abstract sonnet high | 36 | 36 | 98.7% | 94.6% | 6 | 97.3% | 3 (looped 3) | 32 | 0 |
| abstract sonnet low | 36 | 36 | 98.7% | 94.6% | 6 | 97.3% | 3 (looped 3) | 33 | 0 |
| abstract sonnet medium | 36 | 36 | 98.7% | 94.6% | 6 | 97.2% | 3 (looped 3) | 34 | 0 |

## Outcomes, latency, speed and cost

| Setup | Variant | Runs | Repeats | Retried calls | Failures | p50 s | p95 s | Output tokens/s | Cost per item-run | Tokens in, out, cache write, cache read |
|---|---|---|---|---|---|---|---|---|---|---|
| abstract opus high | abstract pages | 36 | 0 | 0 | OUTPUT_SUSPECT 3 | 7.1 | 13.7 | 118 | $0.0505 | 260,334, 38,798, 0, 0 |
| abstract opus low | abstract pages | 36 | 0 | 0 | OUTPUT_SUSPECT 3 | 7.5 | 13.0 | 114 | $0.0500 | 260,334, 38,007, 0, 0 |
| abstract opus medium | abstract pages | 36 | 0 | 0 | OUTPUT_SUSPECT 3 | 7.3 | 13.7 | 117 | $0.0500 | 260,334, 38,011, 0, 0 |
| abstract sonnet high | abstract pages | 36 | 0 | 0 | OUTPUT_SUSPECT 3 | 5.7 | 9.7 | 152 | $0.0250 | 260,334, 38,043, 0, 0 |
| abstract sonnet low | abstract pages | 36 | 0 | 0 | OUTPUT_SUSPECT 3 | 6.8 | 10.4 | 141 | $0.0250 | 260,334, 38,045, 0, 0 |
| abstract sonnet medium | abstract pages | 36 | 0 | 0 | OUTPUT_SUSPECT 3 | 6.6 | 10.5 | 139 | $0.0250 | 260,334, 38,060, 0, 0 |
| metadata opus low | title page alone | 45 | 0 | 0 | none | 3.3 | 4.4 | 57 | $0.0339 | 338,292, 8,643, 0, 0 |
| metadata opus low | title page and cover | 45 | 0 | 0 | none | 3.6 | 4.3 | 54 | $0.0530 | 552,126, 8,780, 0, 0 |
| metadata opus medium | title page alone | 45 | 0 | 0 | none | 3.4 | 6.2 | 59 | $0.0345 | 338,292, 10,025, 0, 0 |
| metadata opus medium | title page and cover | 45 | 0 | 0 | none | 3.7 | 5.5 | 55 | $0.0536 | 552,126, 10,256, 0, 0 |
| metadata sonnet high | title page alone | 45 | 0 | 0 | none | 2.5 | 3.0 | 74 | $0.0169 | 338,292, 8,536, 0, 0 |
| metadata sonnet high | title page and cover | 45 | 0 | 0 | none | 3.3 | 3.9 | 60 | $0.0265 | 552,126, 8,655, 0, 0 |
| metadata sonnet low | title page alone | 45 | 0 | 0 | none | 2.5 | 2.9 | 74 | $0.0169 | 338,292, 8,473, 0, 0 |
| metadata sonnet low | title page and cover | 45 | 0 | 0 | none | 3.2 | 3.8 | 60 | $0.0264 | 552,126, 8,571, 0, 0 |
| metadata sonnet medium | title page alone | 45 | 0 | 0 | none | 2.5 | 3.1 | 73 | $0.0169 | 338,292, 8,492, 0, 0 |
| metadata sonnet medium | title page and cover | 45 | 0 | 0 | none | 3.3 | 3.8 | 61 | $0.0265 | 552,126, 8,682, 0, 0 |

Failed or not scored item-runs:

- item10 abstract sonnet medium (abstract pages): OUTPUT_SUSPECT
- item10 abstract opus high (abstract pages): OUTPUT_SUSPECT
- item10 abstract opus low (abstract pages): OUTPUT_SUSPECT
- item10 abstract opus low (abstract pages): OUTPUT_SUSPECT
- item10 abstract opus medium (abstract pages): OUTPUT_SUSPECT
- item10 abstract opus low (abstract pages): OUTPUT_SUSPECT
- item10 abstract opus medium (abstract pages): OUTPUT_SUSPECT
- item10 abstract sonnet low (abstract pages): OUTPUT_SUSPECT
- item10 abstract sonnet low (abstract pages): OUTPUT_SUSPECT
- item10 abstract sonnet medium (abstract pages): OUTPUT_SUSPECT
- item10 abstract sonnet high (abstract pages): OUTPUT_SUSPECT
- item10 abstract opus medium (abstract pages): OUTPUT_SUSPECT
- item10 abstract sonnet high (abstract pages): OUTPUT_SUSPECT
- item10 abstract sonnet medium (abstract pages): OUTPUT_SUSPECT
- item10 abstract opus high (abstract pages): OUTPUT_SUSPECT
- item10 abstract sonnet high (abstract pages): OUTPUT_SUSPECT
- item10 abstract opus high (abstract pages): OUTPUT_SUSPECT
- item10 abstract sonnet low (abstract pages): OUTPUT_SUSPECT

## Runs (each run on its own: metadata lenient on the scored fields, abstract pooled)

| Setup | Variant | Run 1 | Run 2 | Run 3 |
|---|---|---|---|---|
| abstract opus high | abstract pages | 98.8% | 98.8% | 98.8% |
| abstract opus low | abstract pages | 98.8% | 98.8% | 98.8% |
| abstract opus medium | abstract pages | 98.8% | 98.8% | 98.8% |
| abstract sonnet high | abstract pages | 98.7% | 98.7% | 98.8% |
| abstract sonnet low | abstract pages | 98.7% | 98.7% | 98.7% |
| abstract sonnet medium | abstract pages | 98.7% | 98.7% | 98.7% |
| metadata opus low | title page alone | 87/95 (92%) | 87/95 (92%) | 87/95 (92%) |
| metadata opus low | title page and cover | 87/95 (92%) | 87/95 (92%) | 87/95 (92%) |
| metadata opus medium | title page alone | 87/95 (92%) | 87/95 (92%) | 87/95 (92%) |
| metadata opus medium | title page and cover | 87/95 (92%) | 87/95 (92%) | 87/95 (92%) |
| metadata sonnet high | title page alone | 87/95 (92%) | 87/95 (92%) | 87/95 (92%) |
| metadata sonnet high | title page and cover | 87/95 (92%) | 87/95 (92%) | 87/95 (92%) |
| metadata sonnet low | title page alone | 87/95 (92%) | 87/95 (92%) | 87/95 (92%) |
| metadata sonnet low | title page and cover | 88/95 (93%) | 88/95 (93%) | 87/95 (92%) |
| metadata sonnet medium | title page alone | 87/95 (92%) | 87/95 (92%) | 87/95 (92%) |
| metadata sonnet medium | title page and cover | 87/95 (92%) | 87/95 (92%) | 87/95 (92%) |

## Stability (items whose repeats all agree, field by field; the abstract's spread)

- metadata opus low (title page alone): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata opus low (title page and cover): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 14/15
- metadata opus medium (title page alone): author 15/15, college 15/15, department 14/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata opus medium (title page and cover): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata sonnet high (title page alone): author 15/15, college 14/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata sonnet high (title page and cover): author 15/15, college 14/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata sonnet low (title page alone): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata sonnet low (title page and cover): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 14/15, year 15/15
- metadata sonnet medium (title page alone): author 15/15, college 15/15, department 14/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata sonnet medium (title page and cover): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- abstract opus high: 12 items, abstract_acc@v2 range widest 0.4%, mean 0.0%
- abstract opus low: 12 items, abstract_acc@v2 range widest 0.1%, mean 0.0%
- abstract opus medium: 12 items, abstract_acc@v2 range widest 0.1%, mean 0.0%
- abstract sonnet high: 12 items, abstract_acc@v2 range widest 1.4%, mean 0.1%
- abstract sonnet low: 12 items, abstract_acc@v2 range widest 0.8%, mean 0.1%
- abstract sonnet medium: 12 items, abstract_acc@v2 range widest 0.1%, mean 0.0%

## Noise margins and ties (§3.4: max(2 x SE of the paired per-item differences, 5% of the lower burden); the ds@v1 edit burden per item, the mean of its runs)

| Group | First | Second | Items | First burden | Second burden | Difference | SE | Margin | Lower beyond the margin |
|---|---|---|---|---|---|---|---|---|---|
| abstract | abstract opus high | abstract opus low | 12 | 25.8 | 25.6 | +0.2 | 0.1 | 1.3 | tie |
| abstract | abstract opus high | abstract opus medium | 12 | 25.8 | 25.6 | +0.2 | 0.1 | 1.3 | tie |
| abstract | abstract opus high | abstract sonnet high | 12 | 25.8 | 26.6 | -0.8 | 1.6 | 3.3 | tie |
| abstract | abstract opus high | abstract sonnet low | 12 | 25.8 | 26.9 | -1.1 | 1.0 | 1.9 | tie |
| abstract | abstract opus high | abstract sonnet medium | 12 | 25.8 | 27.4 | -1.6 | 1.4 | 2.9 | tie |
| abstract | abstract opus low | abstract opus medium | 12 | 25.6 | 25.6 | +0.0 | 0.1 | 1.3 | tie |
| abstract | abstract opus low | abstract sonnet high | 12 | 25.6 | 26.6 | -1.0 | 1.6 | 3.3 | tie |
| abstract | abstract opus low | abstract sonnet low | 12 | 25.6 | 26.9 | -1.3 | 0.9 | 1.9 | tie |
| abstract | abstract opus low | abstract sonnet medium | 12 | 25.6 | 27.4 | -1.8 | 1.4 | 2.9 | tie |
| abstract | abstract opus medium | abstract sonnet high | 12 | 25.6 | 26.6 | -1.0 | 1.6 | 3.3 | tie |
| abstract | abstract opus medium | abstract sonnet low | 12 | 25.6 | 26.9 | -1.3 | 0.9 | 1.9 | tie |
| abstract | abstract opus medium | abstract sonnet medium | 12 | 25.6 | 27.4 | -1.8 | 1.4 | 2.8 | tie |
| abstract | abstract sonnet high | abstract sonnet low | 12 | 26.6 | 26.9 | -0.3 | 0.9 | 1.9 | tie |
| abstract | abstract sonnet high | abstract sonnet medium | 12 | 26.6 | 27.4 | -0.7 | 0.8 | 1.6 | tie |
| abstract | abstract sonnet low | abstract sonnet medium | 12 | 26.9 | 27.4 | -0.5 | 0.5 | 1.3 | tie |
| metadata · title page alone | metadata opus low | metadata opus medium | 15 | 12.2 | 12.2 | +0.0 | 0.0 | 0.6 | tie |
| metadata · title page alone | metadata opus low | metadata sonnet high | 15 | 12.2 | 12.2 | +0.0 | 0.0 | 0.6 | tie |
| metadata · title page alone | metadata opus low | metadata sonnet low | 15 | 12.2 | 12.2 | +0.0 | 0.0 | 0.6 | tie |
| metadata · title page alone | metadata opus low | metadata sonnet medium | 15 | 12.2 | 12.2 | +0.0 | 0.0 | 0.6 | tie |
| metadata · title page alone | metadata opus medium | metadata sonnet high | 15 | 12.2 | 12.2 | +0.0 | 0.0 | 0.6 | tie |
| metadata · title page alone | metadata opus medium | metadata sonnet low | 15 | 12.2 | 12.2 | +0.0 | 0.0 | 0.6 | tie |
| metadata · title page alone | metadata opus medium | metadata sonnet medium | 15 | 12.2 | 12.2 | +0.0 | 0.0 | 0.6 | tie |
| metadata · title page alone | metadata sonnet high | metadata sonnet low | 15 | 12.2 | 12.2 | +0.0 | 0.0 | 0.6 | tie |
| metadata · title page alone | metadata sonnet high | metadata sonnet medium | 15 | 12.2 | 12.2 | +0.0 | 0.0 | 0.6 | tie |
| metadata · title page alone | metadata sonnet low | metadata sonnet medium | 15 | 12.2 | 12.2 | +0.0 | 0.0 | 0.6 | tie |
| metadata · title page and cover | metadata opus low | metadata opus medium | 15 | 10.7 | 10.7 | +0.0 | 0.0 | 0.5 | tie |
| metadata · title page and cover | metadata opus low | metadata sonnet high | 15 | 10.7 | 10.7 | +0.0 | 0.0 | 0.5 | tie |
| metadata · title page and cover | metadata opus low | metadata sonnet low | 15 | 10.7 | 9.6 | +1.2 | 1.1 | 2.2 | tie |
| metadata · title page and cover | metadata opus low | metadata sonnet medium | 15 | 10.7 | 10.7 | +0.0 | 0.0 | 0.5 | tie |
| metadata · title page and cover | metadata opus medium | metadata sonnet high | 15 | 10.7 | 10.7 | +0.0 | 0.0 | 0.5 | tie |
| metadata · title page and cover | metadata opus medium | metadata sonnet low | 15 | 10.7 | 9.6 | +1.1 | 1.1 | 2.2 | tie |
| metadata · title page and cover | metadata opus medium | metadata sonnet medium | 15 | 10.7 | 10.7 | +0.0 | 0.0 | 0.5 | tie |
| metadata · title page and cover | metadata sonnet high | metadata sonnet low | 15 | 10.7 | 9.6 | +1.1 | 1.1 | 2.2 | tie |
| metadata · title page and cover | metadata sonnet high | metadata sonnet medium | 15 | 10.7 | 10.7 | +0.0 | 0.0 | 0.5 | tie |
| metadata · title page and cover | metadata sonnet low | metadata sonnet medium | 15 | 9.6 | 10.7 | -1.1 | 1.1 | 2.2 | tie |

Ties (setups within every margin of each other):

- abstract: abstract opus high, abstract opus low, abstract opus medium, abstract sonnet high, abstract sonnet low, abstract sonnet medium
- metadata · title page alone: metadata opus low, metadata opus medium, metadata sonnet high, metadata sonnet low, metadata sonnet medium
- metadata · title page and cover: metadata opus low, metadata opus medium, metadata sonnet high, metadata sonnet low, metadata sonnet medium

## Cover comparison (each metadata setup with the cover against the title page alone)

| Setup | First | Second | Items | First burden | Second burden | Difference | SE | Margin | Lower beyond the margin |
|---|---|---|---|---|---|---|---|---|---|
| metadata opus low | title page and cover | title page alone | 15 | 10.7 | 12.2 | -1.5 | 1.5 | 3.1 | tie |
| metadata opus medium | title page and cover | title page alone | 15 | 10.7 | 12.2 | -1.5 | 1.5 | 3.1 | tie |
| metadata sonnet high | title page and cover | title page alone | 15 | 10.7 | 12.2 | -1.5 | 1.5 | 3.1 | tie |
| metadata sonnet low | title page and cover | title page alone | 15 | 9.6 | 12.2 | -2.6 | 1.8 | 3.7 | tie |
| metadata sonnet medium | title page and cover | title page alone | 15 | 10.7 | 12.2 | -1.5 | 1.5 | 3.1 | tie |

- metadata opus low: cost per item-run $0.0530 with the cover, $0.0339 alone; p50 3.6 and 3.3 s
- metadata opus medium: cost per item-run $0.0536 with the cover, $0.0345 alone; p50 3.7 and 3.4 s
- metadata sonnet high: cost per item-run $0.0265 with the cover, $0.0169 alone; p50 3.3 and 2.5 s
- metadata sonnet low: cost per item-run $0.0264 with the cover, $0.0169 alone; p50 3.2 and 2.5 s
- metadata sonnet medium: cost per item-run $0.0265 with the cover, $0.0169 alone; p50 3.3 and 2.5 s

## Thinking by effort (output tokens, thinking included; the API's thinking tokens and the thinking blocks counted, Q2 (a) of [DOC r37])

| Setup | Call | Effort | Calls | Output tokens mean (min to max) | Calls reporting thinking tokens | Thinking tokens | Calls with a thinking block (of those counted) |
|---|---|---|---|---|---|---|---|
| abstract opus high | page | high | 42 | 924 (182 to 1843) | 42 | 751 | 4 (42) |
| abstract opus low | page | low | 42 | 905 (182 to 1843) | 42 | 0 | 0 (42) |
| abstract opus medium | page | medium | 42 | 905 (182 to 1843) | 42 | 0 | 0 (42) |
| abstract sonnet high | page | high | 42 | 906 (182 to 1844) | 42 | 0 | 0 (42) |
| abstract sonnet low | page | low | 42 | 906 (182 to 1845) | 42 | 0 | 0 (42) |
| abstract sonnet medium | page | medium | 42 | 906 (182 to 1843) | 42 | 0 | 0 (42) |
| metadata opus low | metadata | low | 90 | 194 (121 to 298) | 90 | 0 | 0 (90) |
| metadata opus medium | metadata | medium | 90 | 225 (121 to 772) | 90 | 2,827 | 9 (90) |
| metadata sonnet high | metadata | high | 90 | 191 (121 to 270) | 90 | 0 | 0 (90) |
| metadata sonnet low | metadata | low | 90 | 189 (121 to 264) | 90 | 0 | 0 (90) |
| metadata sonnet medium | metadata | medium | 90 | 191 (121 to 264) | 90 | 0 | 0 (90) |

## Reference defects (reported only, never pooled; each field-run counted; AC-9 of [DOC r36], I-05)

| Item | Field | Kind | Field-runs | Equal to ds@v1, strict | Equal to ds@v1, lenient |
|---|---|---|---|---|---|
| item01 | college | the reference names another college | 30 | 0 | 0 |
| item04 | author | a space printed inside the name is missing | 30 | 0 | 0 |
| item04 | title | a colon the title page does not print | 30 | 0 | 30 |
| item04 | year | the Hijri marker without its printed tatweel form | 30 | 0 | 30 |
| item06 | supervisors | two names in one text | 30 | 0 | 0 |
| item07 | year | null, although the title page prints one | 30 | 0 | 0 |
| item09 | supervisors | two names in one text | 30 | 0 | 0 |
| item15 | college | a book that prints no college | 30 | 0 | 0 |
| item15 | department | a book that prints no department | 30 | 0 | 0 |
| item15 | year | spaces and a marker form the title page does not print | 30 | 0 | 0 |

## Marked (beaten strictly on every S-04 measure and beyond the noise margin by another setup of its component, for metadata within its variant (Q4 (a) of [DOC r37]); the owner decides)

- none

## Timeout (§4.6: intercept + max_tokens at the slowest speed + 30 s†; S-37's spec, Q14 (a))

| Model | Call | Attempts | Intercept s | Slowest s per token | Proposed s |
|---|---|---|---|---|---|
| claude-opus-5-5 | metadata | 180 | 2.0 | 0.03231 | 550 |
| claude-opus-5-5 | page | 126 | 2.5 | 0.01218 | 230 |
| claude-sonnet-5-5 | metadata | 270 | 2.1 | 0.03602 | 610 |
| claude-sonnet-5-5 | page | 126 | 3.2 | 0.04922 | 830 |

## Crops (the photos as sent, beside each item's scores over every setup; the owner judges)

| Item | Role | Sides cut | Kept | Sent px | Visual tokens | Item lenient | Item pooled pages |
|---|---|---|---|---|---|---|---|
| item01 | title_page | top, bottom | 0.893 | 1516x2408 | 4730 | 180/180 (100%) | 99.0% |
| item01 | cover | top, bottom | 0.81 | 1596x2299 | 4731 | 180/180 (100%) | 99.0% |
| item01 | abstract_page | bottom | 0.944 | 1484x2491 | 4717 | 180/180 (100%) | 99.0% |
| item02 | title_page | top, bottom | 0.886 | 1530x2408 | 4730 | 210/210 (100%) | 99.4% |
| item02 | cover | top, right, bottom | 0.81 | 1568x2332 | 4704 | 210/210 (100%) | 99.4% |
| item02 | abstract_page | top, bottom | 0.964 | 1471x2520 | 4770 | 210/210 (100%) | 99.4% |
| item03 | title_page | top, bottom | 0.841 | 1568x2345 | 4704 | 180/210 (86%) | 96.1% |
| item03 | cover | top, bottom | 0.846 | 1568x2360 | 4760 | 180/210 (86%) | 96.1% |
| item03 | abstract_page | left, top, bottom | 0.779 | 1568x2332 | 4704 | 180/210 (86%) | 96.1% |
| item04 | title_page | top, bottom | 0.852 | 1568x2374 | 4760 | 120/120 (100%) | 98.1% |
| item04 | cover | top, bottom | 0.932 | 1486x2464 | 4752 | 120/120 (100%) | 98.1% |
| item04 | abstract_page | top, bottom | 0.768 | 1652x2257 | 4779 | 120/120 (100%) | 98.1% |
| item05 | title_page | top, bottom | 0.849 | 1568x2367 | 4760 | 180/210 (86%) | 99.9% |
| item05 | cover | top, bottom | 0.839 | 1568x2338 | 4704 | 180/210 (86%) | 99.9% |
| item05 | abstract_page | top, bottom | 0.927 | 1495x2464 | 4752 | 180/210 (86%) | 99.9% |
| item05 | abstract_page | top, bottom | 0.945 | 1484x2495 | 4770 | 180/210 (86%) | 99.9% |
| item06 | title_page | top, bottom | 0.82 | 1593x2324 | 4731 | 180/180 (100%) | 99.4% |
| item06 | cover | top, bottom | 0.826 | 1583x2324 | 4731 | 180/180 (100%) | 99.4% |
| item06 | abstract_page | top, bottom | 0.893 | 1516x2408 | 4730 | 180/180 (100%) | 99.4% |
| item07 | title_page | top | 0.887 | 1527x2408 | 4730 | 120/180 (67%) | 99.9% |
| item07 | cover | top, bottom | 0.896 | 1512x2409 | 4698 | 120/180 (67%) | 99.9% |
| item07 | abstract_page | top | 0.968 | 1465x2520 | 4770 | 120/180 (67%) | 99.9% |
| item08 | title_page | top, bottom | 0.938 | 1484x2474 | 4717 | 210/210 (100%) | 94.6% |
| item08 | cover | top, bottom | 0.865 | 1548x2380 | 4760 | 210/210 (100%) | 94.6% |
| item08 | abstract_page | top | 0.981 | 1456x2538 | 4732 | 210/210 (100%) | 94.6% |
| item09 | title_page | top, bottom | 0.893 | 1516x2408 | 4730 | 150/180 (83%) | 99.8% |
| item09 | cover | top | 0.931 | 1489x2464 | 4752 | 150/180 (83%) | 99.8% |
| item09 | abstract_page | top | 0.996 | 1455x2576 | 4784 | 150/180 (83%) | 99.8% |
| item10 | title_page | none | 1.0 | 1449x2576 | 4784 | 180/210 (86%) | 98.2% |
| item10 | cover | top | 0.931 | 1488x2464 | 4752 | 180/210 (86%) | 98.2% |
| item10 | abstract_page | bottom | 0.913 | 1512x2454 | 4752 | 180/210 (86%) | 98.2% |
| item11 | title_page | top | 0.973 | 1457x2520 | 4770 | 210/210 (100%) | 99.6% |
| item11 | cover | top, right, bottom | 0.82 | 1572x2324 | 4731 | 210/210 (100%) | 99.6% |
| item11 | abstract_page | top | 0.952 | 1484x2512 | 4770 | 210/210 (100%) | 99.6% |
| item12 | title_page | top, right, bottom | 0.826 | 1553x2380 | 4760 | 210/210 (100%) | 99.7% |
| item12 | cover | top, bottom | 0.865 | 1548x2380 | 4760 | 210/210 (100%) | 99.7% |
| item12 | abstract_page | top, right, bottom | 0.801 | 1568x2373 | 4760 | 210/210 (100%) | 99.7% |
| item12 | abstract_page | top, bottom | 0.888 | 1525x2408 | 4730 | 210/210 (100%) | 99.7% |
| item13 | title_page | top | 0.968 | 1465x2520 | 4770 | 152/210 (72%) | — |
| item13 | cover | none | 1.0 | 1449x2576 | 4784 | 152/210 (72%) | — |
| item14 | title_page | none | 1.0 | 1449x2576 | 4784 | 210/210 (100%) | — |
| item14 | cover | none | 1.0 | 1449x2576 | 4784 | 210/210 (100%) | — |
| item15 | title_page | none | 1.0 | 1449x2576 | 4784 | 120/120 (100%) | — |
| item15 | cover | top | 0.968 | 1465x2520 | 4770 | 120/120 (100%) | — |
