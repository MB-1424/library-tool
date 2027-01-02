# S-22 rescore report: s22-rescore-20261230T144732Z

Indicative only (ds@v2.1; D-31: no gate, no model choice). Seed 20261224; spent $0.0000; stopped: no.
Rescored without a call from the stored run s15-named-20261224T140514Z.

## Metadata (field_strict@v3, field_lenient@v1 on the scored fields; lenient per field)

| Setup | Variant | Runs | Field-runs | Strict | Lenient | Critical | Edits | title | author | supervisors | year | college | department |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| metadata opus low v1 | title page and cover | 45 | 270 | 270/270 (100%) | 270/270 (100%) | 0 | 0 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 |
| metadata opus medium v1 | title page and cover | 45 | 270 | 270/270 (100%) | 270/270 (100%) | 0 | 0 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 |
| metadata sonnet high v1 | title page and cover | 45 | 270 | 266/270 (99%) | 266/270 (99%) | 0 | 58 | 44/45 | 45/45 | 45/45 | 45/45 | 45/45 | 42/45 |
| metadata sonnet low v1 | title page and cover | 45 | 270 | 269/270 (100%) | 270/270 (100%) | 0 | 1 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 |
| metadata sonnet medium v1 | title page and cover | 45 | 270 | 270/270 (100%) | 270/270 (100%) | 0 | 0 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 |

## Abstract (abstract_acc@v3 pooled, longest_deletion_run@v3, word_recall@v3; §3.4's catastrophic page-runs)

| Setup | Runs | Page-runs | Pooled | Lowest | Longest deletion | Word recall | Catastrophic | Edits per Arabic page | Keywords invented |
|---|---|---|---|---|---|---|---|---|---|
| abstract opus high v1 | 36 | 42 | 99.9% | 96.9% | 1 | 99.8% | 0 (none) | 2 | 0 |
| abstract opus low v1 | 36 | 42 | 100.0% | 99.9% | 0 | 99.9% | 0 (none) | 1 | 0 |
| abstract opus medium v1 | 36 | 42 | 100.0% | 99.9% | 0 | 99.9% | 0 (none) | 0 | 0 |
| abstract sonnet high v1 | 36 | 42 | 99.9% | 98.5% | 4 | 99.8% | 0 (none) | 5 | 0 |
| abstract sonnet low v1 | 36 | 42 | 100.0% | 99.9% | 1 | 99.9% | 0 (none) | 0 | 0 |
| abstract sonnet medium v1 | 36 | 42 | 99.9% | 98.5% | 4 | 99.8% | 0 (none) | 4 | 0 |

## Edit burden (edit_burden@v3, characters per item: the mean of its runs, then over the items; a metadata setup's six fields, an abstract setup's abstract and keywords; the derived language apart)

| Setup | Variant | Items | Burden | Without L1 | Language |
|---|---|---|---|---|---|
| abstract opus high v1 | abstract pages | 12 | 2.2 | 2.2 | — |
| abstract opus low v1 | abstract pages | 12 | 0.2 | 0.2 | — |
| abstract opus medium v1 | abstract pages | 12 | 0.2 | 0.2 | — |
| abstract sonnet high v1 | abstract pages | 12 | 0.2 | 0.2 | — |
| abstract sonnet low v1 | abstract pages | 12 | 0.3 | 0.3 | — |
| abstract sonnet medium v1 | abstract pages | 12 | 0.8 | 0.8 | — |
| metadata opus low v1 | title page and cover | 15 | 0.0 | 0.0 | 45/45 (100%) |
| metadata opus medium v1 | title page and cover | 15 | 0.0 | 0.0 | 45/45 (100%) |
| metadata sonnet high v1 | title page and cover | 15 | 1.3 | 1.3 | 45/45 (100%) |
| metadata sonnet low v1 | title page and cover | 15 | 0.0 | 0.0 | 45/45 (100%) |
| metadata sonnet medium v1 | title page and cover | 15 | 0.0 | 0.0 | 45/45 (100%) |

## Outcomes, latency, speed and cost

| Setup | Variant | Runs | Repeats | Retried calls | Failures | p50 s | p95 s | Output tokens/s | Cost per item-run | Tokens in, out, cache write, cache read |
|---|---|---|---|---|---|---|---|---|---|---|
| abstract opus high v1 | abstract pages | 36 | 0 | 2 | none | 6.6 | 17.1 | 125 | $0.0501 | 260,334, 38,038, 0, 0 |
| abstract opus low v1 | abstract pages | 36 | 0 | 0 | none | 6.6 | 13.0 | 129 | $0.0500 | 260,334, 38,013, 0, 0 |
| abstract opus medium v1 | abstract pages | 36 | 0 | 0 | none | 6.7 | 12.5 | 126 | $0.0500 | 260,334, 38,013, 0, 0 |
| abstract sonnet high v1 | abstract pages | 36 | 0 | 0 | none | 6.0 | 10.3 | 147 | $0.0250 | 260,334, 37,952, 0, 0 |
| abstract sonnet low v1 | abstract pages | 36 | 0 | 0 | none | 6.5 | 10.2 | 148 | $0.0250 | 260,334, 37,775, 0, 0 |
| abstract sonnet medium v1 | abstract pages | 36 | 0 | 0 | none | 6.6 | 10.7 | 142 | $0.0250 | 260,334, 37,877, 0, 0 |
| metadata opus low v1 | title page and cover | 45 | 0 | 0 | none | 3.5 | 5.9 | 51 | $0.0531 | 554,106, 8,717, 0, 0 |
| metadata opus medium v1 | title page and cover | 45 | 0 | 0 | none | 3.7 | 6.4 | 54 | $0.0535 | 554,106, 9,551, 0, 0 |
| metadata sonnet high v1 | title page and cover | 45 | 0 | 0 | none | 3.2 | 5.6 | 59 | $0.0266 | 554,106, 8,671, 0, 0 |
| metadata sonnet low v1 | title page and cover | 45 | 0 | 0 | none | 3.4 | 4.9 | 62 | $0.0266 | 554,106, 8,695, 0, 0 |
| metadata sonnet medium v1 | title page and cover | 45 | 0 | 2 | none | 3.4 | 6.6 | 61 | $0.0266 | 554,106, 8,661, 0, 0 |

Failed or not scored item-runs:

- none

## Runs (each run on its own: metadata lenient on the scored fields, abstract pooled)

| Setup | Variant | Run 1 | Run 2 | Run 3 |
|---|---|---|---|---|
| abstract opus high v1 | abstract pages | 99.8% | 99.9% | 100.0% |
| abstract opus low v1 | abstract pages | 100.0% | 100.0% | 100.0% |
| abstract opus medium v1 | abstract pages | 100.0% | 100.0% | 100.0% |
| abstract sonnet high v1 | abstract pages | 99.9% | 99.9% | 99.9% |
| abstract sonnet low v1 | abstract pages | 100.0% | 100.0% | 100.0% |
| abstract sonnet medium v1 | abstract pages | 99.9% | 99.9% | 99.9% |
| metadata opus low v1 | title page and cover | 90/90 (100%) | 90/90 (100%) | 90/90 (100%) |
| metadata opus medium v1 | title page and cover | 90/90 (100%) | 90/90 (100%) | 90/90 (100%) |
| metadata sonnet high v1 | title page and cover | 89/90 (99%) | 88/90 (98%) | 89/90 (99%) |
| metadata sonnet low v1 | title page and cover | 90/90 (100%) | 90/90 (100%) | 90/90 (100%) |
| metadata sonnet medium v1 | title page and cover | 90/90 (100%) | 90/90 (100%) | 90/90 (100%) |

## Stability (items whose repeats all agree, field by field; the abstract's spread)

- metadata opus low v1 (title page and cover): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata opus medium v1 (title page and cover): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata sonnet high v1 (title page and cover): author 15/15, college 14/15, department 15/15, language 15/15, supervisors 15/15, title 14/15, year 15/15
- metadata sonnet low v1 (title page and cover): author 15/15, college 15/15, department 14/15, language 15/15, supervisors 15/15, title 15/15, year 14/15
- metadata sonnet medium v1 (title page and cover): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- abstract opus high v1: 12 items, abstract_acc@v3 range widest 3.1%, mean 0.3%
- abstract opus low v1: 12 items, abstract_acc@v3 range widest 0.1%, mean 0.0%
- abstract opus medium v1: 12 items, abstract_acc@v3 range widest 0.1%, mean 0.0%
- abstract sonnet high v1: 12 items, abstract_acc@v3 range widest 0.1%, mean 0.0%
- abstract sonnet low v1: 12 items, abstract_acc@v3 range widest 0.1%, mean 0.0%
- abstract sonnet medium v1: 12 items, abstract_acc@v3 range widest 1.4%, mean 0.2%

## Noise margins and ties (§3.4: max(2 x SE of the paired per-item differences, 5% of the lower burden); the edit_burden@v3 per item, the mean of its runs)

| Group | First | Second | Items | First burden | Second burden | Difference | SE | Margin | Lower beyond the margin |
|---|---|---|---|---|---|---|---|---|---|
| abstract | abstract opus high v1 | abstract opus low v1 | 12 | 2.2 | 0.2 | +2.0 | 1.5 | 3.1 | tie |
| abstract | abstract opus high v1 | abstract opus medium v1 | 12 | 2.2 | 0.2 | +1.9 | 1.5 | 3.1 | tie |
| abstract | abstract opus high v1 | abstract sonnet high v1 | 12 | 2.2 | 0.2 | +1.9 | 1.5 | 3.1 | tie |
| abstract | abstract opus high v1 | abstract sonnet low v1 | 12 | 2.2 | 0.3 | +1.9 | 1.5 | 3.1 | tie |
| abstract | abstract opus high v1 | abstract sonnet medium v1 | 12 | 2.2 | 0.8 | +1.4 | 1.5 | 3.0 | tie |
| abstract | abstract opus low v1 | abstract opus medium v1 | 12 | 0.2 | 0.2 | -0.0 | 0.1 | 0.2 | tie |
| abstract | abstract opus low v1 | abstract sonnet high v1 | 12 | 0.2 | 0.2 | -0.0 | 0.1 | 0.2 | tie |
| abstract | abstract opus low v1 | abstract sonnet low v1 | 12 | 0.2 | 0.3 | -0.1 | 0.1 | 0.2 | tie |
| abstract | abstract opus low v1 | abstract sonnet medium v1 | 12 | 0.2 | 0.8 | -0.6 | 0.6 | 1.2 | tie |
| abstract | abstract opus medium v1 | abstract sonnet high v1 | 12 | 0.2 | 0.2 | +0.0 | 0.0 | 0.0 | tie |
| abstract | abstract opus medium v1 | abstract sonnet low v1 | 12 | 0.2 | 0.3 | -0.1 | 0.1 | 0.1 | tie |
| abstract | abstract opus medium v1 | abstract sonnet medium v1 | 12 | 0.2 | 0.8 | -0.6 | 0.6 | 1.2 | tie |
| abstract | abstract sonnet high v1 | abstract sonnet low v1 | 12 | 0.2 | 0.3 | -0.1 | 0.1 | 0.1 | tie |
| abstract | abstract sonnet high v1 | abstract sonnet medium v1 | 12 | 0.2 | 0.8 | -0.6 | 0.6 | 1.2 | tie |
| abstract | abstract sonnet low v1 | abstract sonnet medium v1 | 12 | 0.3 | 0.8 | -0.5 | 0.6 | 1.2 | tie |
| metadata · title page and cover | metadata opus low v1 | metadata opus medium v1 | 15 | 0.0 | 0.0 | +0.0 | 0.0 | 0.0 | tie |
| metadata · title page and cover | metadata opus low v1 | metadata sonnet high v1 | 15 | 0.0 | 1.3 | -1.3 | 0.9 | 1.8 | tie |
| metadata · title page and cover | metadata opus low v1 | metadata sonnet low v1 | 15 | 0.0 | 0.0 | -0.0 | 0.0 | 0.0 | tie |
| metadata · title page and cover | metadata opus low v1 | metadata sonnet medium v1 | 15 | 0.0 | 0.0 | +0.0 | 0.0 | 0.0 | tie |
| metadata · title page and cover | metadata opus medium v1 | metadata sonnet high v1 | 15 | 0.0 | 1.3 | -1.3 | 0.9 | 1.8 | tie |
| metadata · title page and cover | metadata opus medium v1 | metadata sonnet low v1 | 15 | 0.0 | 0.0 | -0.0 | 0.0 | 0.0 | tie |
| metadata · title page and cover | metadata opus medium v1 | metadata sonnet medium v1 | 15 | 0.0 | 0.0 | +0.0 | 0.0 | 0.0 | tie |
| metadata · title page and cover | metadata sonnet high v1 | metadata sonnet low v1 | 15 | 1.3 | 0.0 | +1.3 | 0.9 | 1.8 | tie |
| metadata · title page and cover | metadata sonnet high v1 | metadata sonnet medium v1 | 15 | 1.3 | 0.0 | +1.3 | 0.9 | 1.8 | tie |
| metadata · title page and cover | metadata sonnet low v1 | metadata sonnet medium v1 | 15 | 0.0 | 0.0 | +0.0 | 0.0 | 0.0 | tie |

Ties (setups within every margin of each other):

- abstract: abstract opus high v1, abstract opus low v1, abstract opus medium v1, abstract sonnet high v1, abstract sonnet low v1, abstract sonnet medium v1
- metadata · title page and cover: metadata opus low v1, metadata opus medium v1, metadata sonnet high v1, metadata sonnet low v1, metadata sonnet medium v1

## Cover comparison (each metadata setup with the cover against the title page alone)

| Setup | First | Second | Items | First burden | Second burden | Difference | SE | Margin | Lower beyond the margin |
|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — | none |


## Thinking by effort (output tokens, thinking included; the API's thinking tokens and the thinking blocks counted, Q2 (a) of [DOC r37])

| Setup | Call | Effort | Calls | Output tokens mean (min to max) | Calls reporting thinking tokens | Thinking tokens | Calls with a thinking block (of those counted) |
|---|---|---|---|---|---|---|---|
| abstract opus high v1 | page | high | 42 | 906 (182 to 1845) | 42 | 0 | 0 (42) |
| abstract opus low v1 | page | low | 42 | 905 (182 to 1843) | 42 | 0 | 0 (42) |
| abstract opus medium v1 | page | medium | 42 | 905 (182 to 1843) | 42 | 0 | 0 (42) |
| abstract sonnet high v1 | page | high | 42 | 904 (182 to 1843) | 42 | 0 | 0 (42) |
| abstract sonnet low v1 | page | low | 42 | 899 (182 to 1843) | 42 | 0 | 0 (42) |
| abstract sonnet medium v1 | page | medium | 42 | 902 (182 to 1843) | 42 | 0 | 0 (42) |
| metadata opus low v1 | metadata | low | 45 | 194 (121 to 291) | 45 | 0 | 0 (45) |
| metadata opus medium v1 | metadata | medium | 45 | 212 (149 to 414) | 45 | 740 | 3 (45) |
| metadata sonnet high v1 | metadata | high | 45 | 193 (121 to 290) | 45 | 0 | 0 (45) |
| metadata sonnet low v1 | metadata | low | 45 | 193 (121 to 264) | 45 | 0 | 0 (45) |
| metadata sonnet medium v1 | metadata | medium | 45 | 192 (121 to 264) | 45 | 0 | 0 (45) |

## Marked (beaten strictly on every S-04 measure and beyond the noise margin by another setup of its component, for metadata within its variant (Q4 (a) of [DOC r37]); the owner decides)

- none

## Timeout (§4.6: intercept + max_tokens at the slowest speed + 30 s†; S-37's spec, Q14 (a))

| Model | Call | Attempts | Intercept s | Slowest s per token | Proposed s |
|---|---|---|---|---|---|
| claude-opus-5-5 | metadata | 90 | 2.1 | 0.02255 | 400 |
| claude-opus-5-5 | page | 126 | 1.7 | 0.01517 | 280 |
| claude-sonnet-5-5 | metadata | 135 | 1.8 | 0.05916 | 980 |
| claude-sonnet-5-5 | page | 126 | 2.7 | 0.01801 | 330 |

## Crops (the photos as sent, beside each item's scores over every setup; the owner judges)

| Item | Role | Sides cut | Kept | Sent px | Visual tokens | Item lenient | Item pooled pages |
|---|---|---|---|---|---|---|---|
| item01 | title_page | top, bottom | 0.893 | 1516x2408 | 4730 | 90/90 (100%) | 99.9% |
| item01 | cover | top, bottom | 0.81 | 1596x2299 | 4731 | 90/90 (100%) | 99.9% |
| item01 | abstract_page | bottom | 0.944 | 1484x2491 | 4717 | 90/90 (100%) | 99.9% |
| item02 | title_page | top, bottom | 0.886 | 1530x2408 | 4730 | 90/90 (100%) | 99.9% |
| item02 | cover | top, right, bottom | 0.81 | 1568x2332 | 4704 | 90/90 (100%) | 99.9% |
| item02 | abstract_page | top, bottom | 0.964 | 1471x2520 | 4770 | 90/90 (100%) | 99.9% |
| item03 | title_page | top, bottom | 0.841 | 1568x2345 | 4704 | 90/90 (100%) | 99.6% |
| item03 | cover | top, bottom | 0.846 | 1568x2360 | 4760 | 90/90 (100%) | 99.6% |
| item03 | abstract_page | left, top, bottom | 0.779 | 1568x2332 | 4704 | 90/90 (100%) | 99.6% |
| item04 | title_page | top, bottom | 0.852 | 1568x2374 | 4760 | 90/90 (100%) | 100.0% |
| item04 | cover | top, bottom | 0.932 | 1486x2464 | 4752 | 90/90 (100%) | 100.0% |
| item04 | abstract_page | top, bottom | 0.768 | 1652x2257 | 4779 | 90/90 (100%) | 100.0% |
| item05 | title_page | top, bottom | 0.849 | 1568x2367 | 4760 | 90/90 (100%) | 99.9% |
| item05 | cover | top, bottom | 0.839 | 1568x2338 | 4704 | 90/90 (100%) | 99.9% |
| item05 | abstract_page | top, bottom | 0.927 | 1495x2464 | 4752 | 90/90 (100%) | 99.9% |
| item05 | abstract_page | top, bottom | 0.945 | 1484x2495 | 4770 | 90/90 (100%) | 99.9% |
| item06 | title_page | top, bottom | 0.82 | 1593x2324 | 4731 | 90/90 (100%) | 100.0% |
| item06 | cover | top, bottom | 0.826 | 1583x2324 | 4731 | 90/90 (100%) | 100.0% |
| item06 | abstract_page | top, bottom | 0.893 | 1516x2408 | 4730 | 90/90 (100%) | 100.0% |
| item07 | title_page | top | 0.887 | 1527x2408 | 4730 | 90/90 (100%) | 100.0% |
| item07 | cover | top, bottom | 0.896 | 1512x2409 | 4698 | 90/90 (100%) | 100.0% |
| item07 | abstract_page | top | 0.968 | 1465x2520 | 4770 | 90/90 (100%) | 100.0% |
| item08 | title_page | top, bottom | 0.938 | 1484x2474 | 4717 | 90/90 (100%) | 99.8% |
| item08 | cover | top, bottom | 0.865 | 1548x2380 | 4760 | 90/90 (100%) | 99.8% |
| item08 | abstract_page | top | 0.981 | 1456x2538 | 4732 | 90/90 (100%) | 99.8% |
| item09 | title_page | top, bottom | 0.893 | 1516x2408 | 4730 | 90/90 (100%) | 100.0% |
| item09 | cover | top | 0.931 | 1489x2464 | 4752 | 90/90 (100%) | 100.0% |
| item09 | abstract_page | top | 0.996 | 1455x2576 | 4784 | 90/90 (100%) | 100.0% |
| item10 | title_page | none | 1.0 | 1449x2576 | 4784 | 90/90 (100%) | 100.0% |
| item10 | cover | top | 0.931 | 1488x2464 | 4752 | 90/90 (100%) | 100.0% |
| item10 | abstract_page | bottom | 0.913 | 1512x2454 | 4752 | 90/90 (100%) | 100.0% |
| item11 | title_page | top | 0.973 | 1457x2520 | 4770 | 90/90 (100%) | 100.0% |
| item11 | cover | top, right, bottom | 0.82 | 1572x2324 | 4731 | 90/90 (100%) | 100.0% |
| item11 | abstract_page | top | 0.952 | 1484x2512 | 4770 | 90/90 (100%) | 100.0% |
| item12 | title_page | top, right, bottom | 0.826 | 1553x2380 | 4760 | 87/90 (97%) | 100.0% |
| item12 | cover | top, bottom | 0.865 | 1548x2380 | 4760 | 87/90 (97%) | 100.0% |
| item12 | abstract_page | top, right, bottom | 0.801 | 1568x2373 | 4760 | 87/90 (97%) | 100.0% |
| item12 | abstract_page | top, bottom | 0.888 | 1525x2408 | 4730 | 87/90 (97%) | 100.0% |
| item13 | title_page | top | 0.968 | 1465x2520 | 4770 | 89/90 (99%) | — |
| item13 | cover | none | 1.0 | 1449x2576 | 4784 | 89/90 (99%) | — |
| item14 | title_page | none | 1.0 | 1449x2576 | 4784 | 90/90 (100%) | — |
| item14 | cover | none | 1.0 | 1449x2576 | 4784 | 90/90 (100%) | — |
| item15 | title_page | none | 1.0 | 1449x2576 | 4784 | 90/90 (100%) | — |
| item15 | cover | top | 0.968 | 1465x2520 | 4770 | 90/90 (100%) | — |
