# S-14 named report: s14-named-20261223T083312Z

Indicative only (ds@v2; D-31: no gate, no model choice). Seed 20261222; spent $7.2164; stopped: no.

## The rule that metadata.v0-year adds to metadata.v0 (S-14; decision 1 (a) of [DOC r52])

Verdict, by the rule fixed before the run: the rule is kept: no count is lower with metadata.v0-year.

| Setup | Field | Item-runs | Strict v0 | v0-year | Lenient v0 | v0-year |
|---|---|---|---|---|---|---|
| metadata opus medium | title | 45 | 44 | 45 | 44 | 45 |
| metadata opus medium | author | 45 | 45 | 45 | 45 | 45 |
| metadata opus medium | supervisors | 45 | 45 | 45 | 45 | 45 |
| metadata opus medium | year (strict reported, not counted) | 45 | 42 | 42 | 45 | 45 |
| metadata opus medium | college | 45 | 45 | 45 | 45 | 45 |
| metadata opus medium | department | 45 | 45 | 45 | 45 | 45 |
| metadata opus medium | language | 45 | 45 | 45 | 45 | 45 |
| metadata sonnet medium | title | 45 | 45 | 45 | 45 | 45 |
| metadata sonnet medium | author | 45 | 45 | 45 | 45 | 45 |
| metadata sonnet medium | supervisors | 45 | 45 | 45 | 45 | 45 |
| metadata sonnet medium | year (strict reported, not counted) | 45 | 42 | 42 | 45 | 45 |
| metadata sonnet medium | college | 45 | 45 | 45 | 45 | 45 |
| metadata sonnet medium | department | 45 | 45 | 45 | 45 | 45 |
| metadata sonnet medium | language | 45 | 45 | 45 | 45 | 45 |

Not right (item-runs, strict and lenient):

- metadata opus medium v0: item10 year 3 and 0
- metadata opus medium v0: item13 title 1 and 1
- metadata opus medium v0-year: item10 year 3 and 0
- metadata sonnet medium v0: item10 year 3 and 0
- metadata sonnet medium v0-year: item10 year 3 and 0

Lost to infrastructure, so out of both versions: none.

## Metadata (field_strict@v3, field_lenient@v1 on the scored fields; lenient per field)

| Setup | Variant | Runs | Field-runs | Strict | Lenient | Critical | Edits | title | author | supervisors | year | college | department |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| metadata opus medium v0 | title page and cover | 45 | 270 | 266/270 (99%) | 269/270 (100%) | 0 | 31 | 44/45 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 |
| metadata opus medium v0-year | title page and cover | 45 | 270 | 267/270 (99%) | 270/270 (100%) | 0 | 6 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 |
| metadata sonnet medium v0 | title page and cover | 45 | 270 | 267/270 (99%) | 270/270 (100%) | 0 | 6 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 |
| metadata sonnet medium v0-year | title page and cover | 45 | 270 | 267/270 (99%) | 270/270 (100%) | 0 | 6 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 | 45/45 |

## Abstract (abstract_acc@v3 pooled, longest_deletion_run@v3, word_recall@v3; §3.4's catastrophic page-runs)

| Setup | Runs | Page-runs | Pooled | Lowest | Longest deletion | Word recall | Catastrophic | Edits per Arabic page | Keywords invented |
|---|---|---|---|---|---|---|---|---|---|

## Edit burden (edit_burden@v3, characters per item: the mean of its runs, then over the items; a metadata setup's six fields, an abstract setup's abstract and keywords; the derived language apart)

| Setup | Variant | Items | Burden | Without L1 | Language |
|---|---|---|---|---|---|
| metadata opus medium v0 | title page and cover | 15 | 0.7 | 0.7 | 45/45 (100%) |
| metadata opus medium v0-year | title page and cover | 15 | 0.1 | 0.1 | 45/45 (100%) |
| metadata sonnet medium v0 | title page and cover | 15 | 0.1 | 0.1 | 45/45 (100%) |
| metadata sonnet medium v0-year | title page and cover | 15 | 0.1 | 0.1 | 45/45 (100%) |

## Outcomes, latency, speed and cost

| Setup | Variant | Runs | Repeats | Retried calls | Failures | p50 s | p95 s | Output tokens/s | Cost per item-run | Tokens in, out, cache write, cache read |
|---|---|---|---|---|---|---|---|---|---|---|
| metadata opus medium v0 | title page and cover | 45 | 0 | 0 | none | 4.4 | 6.7 | 50 | $0.0539 | 552,126, 10,846, 0, 0 |
| metadata opus medium v0-year | title page and cover | 45 | 0 | 0 | none | 3.1 | 5.6 | 65 | $0.0534 | 554,106, 9,438, 0, 0 |
| metadata sonnet medium v0 | title page and cover | 45 | 0 | 0 | none | 3.4 | 7.1 | 56 | $0.0265 | 552,126, 8,662, 0, 0 |
| metadata sonnet medium v0-year | title page and cover | 45 | 0 | 0 | none | 3.4 | 4.4 | 60 | $0.0266 | 554,106, 8,674, 0, 0 |

Failed or not scored item-runs:

- none

## Runs (each run on its own: metadata lenient on the scored fields, abstract pooled)

| Setup | Variant | Run 1 | Run 2 | Run 3 |
|---|---|---|---|---|
| metadata opus medium v0 | title page and cover | 90/90 (100%) | 90/90 (100%) | 89/90 (99%) |
| metadata opus medium v0-year | title page and cover | 90/90 (100%) | 90/90 (100%) | 90/90 (100%) |
| metadata sonnet medium v0 | title page and cover | 90/90 (100%) | 90/90 (100%) | 90/90 (100%) |
| metadata sonnet medium v0-year | title page and cover | 90/90 (100%) | 90/90 (100%) | 90/90 (100%) |

## Stability (items whose repeats all agree, field by field; the abstract's spread)

- metadata opus medium v0 (title page and cover): author 15/15, college 15/15, department 14/15, language 15/15, supervisors 15/15, title 14/15, year 15/15
- metadata opus medium v0-year (title page and cover): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata sonnet medium v0 (title page and cover): author 15/15, college 15/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15
- metadata sonnet medium v0-year (title page and cover): author 15/15, college 14/15, department 15/15, language 15/15, supervisors 15/15, title 15/15, year 15/15

## Noise margins and ties (§3.4: max(2 x SE of the paired per-item differences, 5% of the lower burden); the edit_burden@v3 per item, the mean of its runs)

| Group | First | Second | Items | First burden | Second burden | Difference | SE | Margin | Lower beyond the margin |
|---|---|---|---|---|---|---|---|---|---|
| metadata · title page and cover | metadata opus medium v0 | metadata opus medium v0-year | 15 | 0.7 | 0.1 | +0.6 | 0.6 | 1.1 | tie |
| metadata · title page and cover | metadata opus medium v0 | metadata sonnet medium v0 | 15 | 0.7 | 0.1 | +0.6 | 0.6 | 1.1 | tie |
| metadata · title page and cover | metadata opus medium v0 | metadata sonnet medium v0-year | 15 | 0.7 | 0.1 | +0.6 | 0.6 | 1.1 | tie |
| metadata · title page and cover | metadata opus medium v0-year | metadata sonnet medium v0 | 15 | 0.1 | 0.1 | +0.0 | 0.0 | 0.0 | tie |
| metadata · title page and cover | metadata opus medium v0-year | metadata sonnet medium v0-year | 15 | 0.1 | 0.1 | +0.0 | 0.0 | 0.0 | tie |
| metadata · title page and cover | metadata sonnet medium v0 | metadata sonnet medium v0-year | 15 | 0.1 | 0.1 | +0.0 | 0.0 | 0.0 | tie |

Ties (setups within every margin of each other):

- metadata · title page and cover: metadata opus medium v0, metadata opus medium v0-year, metadata sonnet medium v0, metadata sonnet medium v0-year

## Cover comparison (each metadata setup with the cover against the title page alone)

| Setup | First | Second | Items | First burden | Second burden | Difference | SE | Margin | Lower beyond the margin |
|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — | none |


## Thinking by effort (output tokens, thinking included; the API's thinking tokens and the thinking blocks counted, Q2 (a) of [DOC r37])

| Setup | Call | Effort | Calls | Output tokens mean (min to max) | Calls reporting thinking tokens | Thinking tokens | Calls with a thinking block (of those counted) |
|---|---|---|---|---|---|---|---|
| metadata opus medium v0 | metadata | medium | 45 | 241 (149 to 641) | 45 | 2,170 | 8 (45) |
| metadata opus medium v0-year | metadata | medium | 45 | 210 (149 to 411) | 45 | 643 | 3 (45) |
| metadata sonnet medium v0 | metadata | medium | 45 | 192 (121 to 264) | 45 | 0 | 0 (45) |
| metadata sonnet medium v0-year | metadata | medium | 45 | 193 (121 to 264) | 45 | 0 | 0 (45) |

## Marked (beaten strictly on every S-04 measure and beyond the noise margin by another setup of its component, for metadata within its variant (Q4 (a) of [DOC r37]); the owner decides)

- none

## Timeout (§4.6: intercept + max_tokens at the slowest speed + 30 s†; S-37's spec, Q14 (a))

| Model | Call | Attempts | Intercept s | Slowest s per token | Proposed s |
|---|---|---|---|---|---|
| claude-opus-5-5 | metadata | 90 | 1.7 | 0.02608 | 450 |
| claude-sonnet-5-5 | metadata | 90 | 3.7 | 0.04650 | 780 |

## Crops (the photos as sent, beside each item's scores over every setup; the owner judges)

| Item | Role | Sides cut | Kept | Sent px | Visual tokens | Item lenient | Item pooled pages |
|---|---|---|---|---|---|---|---|
| item01 | title_page | top, bottom | 0.893 | 1516x2408 | 4730 | 72/72 (100%) | — |
| item01 | cover | top, bottom | 0.81 | 1596x2299 | 4731 | 72/72 (100%) | — |
| item01 | abstract_page | bottom | 0.944 | 1484x2491 | 4717 | 72/72 (100%) | — |
| item02 | title_page | top, bottom | 0.886 | 1530x2408 | 4730 | 72/72 (100%) | — |
| item02 | cover | top, right, bottom | 0.81 | 1568x2332 | 4704 | 72/72 (100%) | — |
| item02 | abstract_page | top, bottom | 0.964 | 1471x2520 | 4770 | 72/72 (100%) | — |
| item03 | title_page | top, bottom | 0.841 | 1568x2345 | 4704 | 72/72 (100%) | — |
| item03 | cover | top, bottom | 0.846 | 1568x2360 | 4760 | 72/72 (100%) | — |
| item03 | abstract_page | left, top, bottom | 0.779 | 1568x2332 | 4704 | 72/72 (100%) | — |
| item04 | title_page | top, bottom | 0.852 | 1568x2374 | 4760 | 72/72 (100%) | — |
| item04 | cover | top, bottom | 0.932 | 1486x2464 | 4752 | 72/72 (100%) | — |
| item04 | abstract_page | top, bottom | 0.768 | 1652x2257 | 4779 | 72/72 (100%) | — |
| item05 | title_page | top, bottom | 0.849 | 1568x2367 | 4760 | 72/72 (100%) | — |
| item05 | cover | top, bottom | 0.839 | 1568x2338 | 4704 | 72/72 (100%) | — |
| item05 | abstract_page | top, bottom | 0.927 | 1495x2464 | 4752 | 72/72 (100%) | — |
| item05 | abstract_page | top, bottom | 0.945 | 1484x2495 | 4770 | 72/72 (100%) | — |
| item06 | title_page | top, bottom | 0.82 | 1593x2324 | 4731 | 72/72 (100%) | — |
| item06 | cover | top, bottom | 0.826 | 1583x2324 | 4731 | 72/72 (100%) | — |
| item06 | abstract_page | top, bottom | 0.893 | 1516x2408 | 4730 | 72/72 (100%) | — |
| item07 | title_page | top | 0.887 | 1527x2408 | 4730 | 72/72 (100%) | — |
| item07 | cover | top, bottom | 0.896 | 1512x2409 | 4698 | 72/72 (100%) | — |
| item07 | abstract_page | top | 0.968 | 1465x2520 | 4770 | 72/72 (100%) | — |
| item08 | title_page | top, bottom | 0.938 | 1484x2474 | 4717 | 72/72 (100%) | — |
| item08 | cover | top, bottom | 0.865 | 1548x2380 | 4760 | 72/72 (100%) | — |
| item08 | abstract_page | top | 0.981 | 1456x2538 | 4732 | 72/72 (100%) | — |
| item09 | title_page | top, bottom | 0.893 | 1516x2408 | 4730 | 72/72 (100%) | — |
| item09 | cover | top | 0.931 | 1489x2464 | 4752 | 72/72 (100%) | — |
| item09 | abstract_page | top | 0.996 | 1455x2576 | 4784 | 72/72 (100%) | — |
| item10 | title_page | none | 1.0 | 1449x2576 | 4784 | 72/72 (100%) | — |
| item10 | cover | top | 0.931 | 1488x2464 | 4752 | 72/72 (100%) | — |
| item10 | abstract_page | bottom | 0.913 | 1512x2454 | 4752 | 72/72 (100%) | — |
| item11 | title_page | top | 0.973 | 1457x2520 | 4770 | 72/72 (100%) | — |
| item11 | cover | top, right, bottom | 0.82 | 1572x2324 | 4731 | 72/72 (100%) | — |
| item11 | abstract_page | top | 0.952 | 1484x2512 | 4770 | 72/72 (100%) | — |
| item12 | title_page | top, right, bottom | 0.826 | 1553x2380 | 4760 | 72/72 (100%) | — |
| item12 | cover | top, bottom | 0.865 | 1548x2380 | 4760 | 72/72 (100%) | — |
| item12 | abstract_page | top, right, bottom | 0.801 | 1568x2373 | 4760 | 72/72 (100%) | — |
| item12 | abstract_page | top, bottom | 0.888 | 1525x2408 | 4730 | 72/72 (100%) | — |
| item13 | title_page | top | 0.968 | 1465x2520 | 4770 | 71/72 (99%) | — |
| item13 | cover | none | 1.0 | 1449x2576 | 4784 | 71/72 (99%) | — |
| item14 | title_page | none | 1.0 | 1449x2576 | 4784 | 72/72 (100%) | — |
| item14 | cover | none | 1.0 | 1449x2576 | 4784 | 72/72 (100%) | — |
| item15 | title_page | none | 1.0 | 1449x2576 | 4784 | 72/72 (100%) | — |
| item15 | cover | top | 0.968 | 1465x2520 | 4770 | 72/72 (100%) | — |
