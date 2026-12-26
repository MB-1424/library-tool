# S-15 V2 baseline: s15-v2-baseline-20261226T105536Z

V2's committed outputs (July 2026, one run) on ds@v2.1, no call made; abstract_acc@v3 on whole pages, field_lenient@v1 and field_strict@v3 on the values as stored. S-15 sets the bars.

- B_abs: 96.2% pooled over 17 pages
- B_abs_ar: 92.3% pooled over 8 Arabic pages
- B_meta: 48/72 (67%) lenient over 12 items; strict 41/72 (57%)

| Field | Lenient | Strict |
|---|---|---|
| title | 9/12 (75%) | 8/12 (67%) |
| author | 9/12 (75%) | 9/12 (75%) |
| supervisors | 3/12 (25%) | 3/12 (25%) |
| year | 7/12 (58%) | 1/12 (8%) |
| college | 10/12 (83%) | 10/12 (83%) |
| department | 10/12 (83%) | 10/12 (83%) |
| language (apart) | 11/12 (92%) | 11/12 (92%) |

| Item | Photo | Language | Accuracy | Edits | Characters | Longest deletion | Word recall | Checks |
|---|---|---|---|---|---|---|---|---|
| item01 | abstract1.jpg | arabic | 94.6% | 108 | 2004 | 2 | 72.6% | none |
| item01 | abstractEN.jpg | english | 99.6% | 10 | 2741 | 0 | 99.7% | none |
| item02 | abstract1.jpg | arabic | 94.8% | 100 | 1924 | 4 | 77.1% | none |
| item03 | abstract1.jpg | arabic | 96.4% | 72 | 1986 | 4 | 82.3% | none |
| item04 | abstract1.jpg | arabic | 82.1% | 291 | 1624 | 8 | 53.6% | deletion_run |
| item05 | abstract1.jpg | english | 99.9% | 3 | 2555 | 0 | 99.2% | none |
| item05 | abstract2.jpg | english | 99.9% | 1 | 827 | 0 | 99.2% | none |
| item06 | abstract1.jpg | arabic | 87.2% | 179 | 1402 | 5 | 63.7% | none |
| item06 | abstractEN.jpg | english | 99.9% | 2 | 1490 | 0 | 100.0% | none |
| item08 | abstract1.jpg | arabic | 90.3% | 149 | 1542 | 5 | 76.5% | none |
| item08 | abstractEN.jpg | english | 96.8% | 57 | 1756 | 0 | 100.0% | none |
| item09 | abstract1.jpg | arabic | 96.4% | 66 | 1840 | 1 | 84.4% | none |
| item09 | abstractEN.jpg | english | 99.6% | 11 | 2497 | 0 | 99.4% | none |
| item10 | abstract1.jpg | arabic | 92.9% | 180 | 2538 | 6 | 64.8% | none |
| item11 | abstract1.jpg | english | 100.0% | 1 | 2460 | 0 | 100.0% | none |
| item12 | abstract1.jpg | english | 99.8% | 5 | 2679 | 0 | 99.4% | none |
| item12 | abstract2.jpg | english | 99.5% | 3 | 575 | 0 | 100.0% | none |

Left out:

- item03: V2's metadata is all null
- item07: no V2 output, neither metadata nor 1 abstract page(s)
- item12: V2's metadata is all null
