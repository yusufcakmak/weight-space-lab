# Null controls · How much of an editing benchmark can a rule pass without reading the question?

**On RippleEdits `recent`, a rule that repeats the edited object for every question averages 58.8 points. ROME averages 63.0.** With only the five criteria that have at least 20 cases, the rule averages 50.6 and ROME 62.0. ROME's advantage is in three of the six criteria.

**These numbers describe our ROME runs, not the published table.** Our second attempt to reproduce the RippleEdits GPT-2 XL ROME rows failed its registered rule, by half a point on one of three splits. Both results are below.

[Anchor result](#does-our-harness-reproduce-the-rippleedits-table) · [Null controls](#what-can-a-rule-earn-without-reading-the-question) · [Recount](#recount-the-results) · [Limits](#limits)

Both rules were public before the measurement they constrain: the [anchor](../../registrations/phase4-anchor-002.json) before its run, and the [null controls](../../registrations/null-controls-001.json) before the 735 edits scored here were made.

## Does our harness reproduce the RippleEdits table?

**No, not under the rule we registered.** All three splits had to pass. Popular missed.

| Split | Criteria scored | Our mean | Paper mean | Gap, limit ±10 | Criteria within 15 points | Result |
|---|---:|---:|---:|---:|---:|---|
| Recent | 5 | 62.06 | 59.60 | +2.46 | 4 of 5 | passes |
| Random | 3 | 42.03 | 41.37 | +0.66 | 2 of 3 | passes |
| Popular | 3 | 34.04 | 23.53 | **+10.51** | 2 of 3 | **fails** |

Paper values are from [RippleEdits](https://github.com/edenbiran/RippleEdits) (Cohen et al., TACL 2024), Tables 3–5, GPT-2 XL with ROME. Means cover the criteria with at least 20 cases in our run, on both sides.

- **Where popular misses.** Relation Specificity is 39.9 (95% interval 30.9 to 48.9, 97 cases) against 18.5 in the paper. We have not established the cause.
- **A passing split can still hide a large gap.** Logical Generalization on random is 23.8 points below the paper, and Compositionality I on recent is 19.0 points above.
- **This was the second attempt.** The first, on development data under the paper's rules, also failed. We do not claim to reproduce these rows, and the limits stay as registered.

**The run.** All 735 edits were applied, one at a time, and each was rolled back to the original weight hash. All 2,768 repeated answers of the unedited model, and all 592 repeated answers after 37 of the rollbacks, were identical. The edit reached its target in 376 of 379 recent cases, 179 of 194 random and 137 of 162 popular.

## What can a rule earn without reading the question?

Two controls are scored beside ROME on the same cases and the same tests. **Empty** answers nothing. **Echo** repeats the edited object for every question. The primary split is `recent`, with 375 cases whose edit succeeded.

| Criterion | Cases | Empty | Echo | ROME |
|---|---:|---:|---:|---:|
| Logical Generalization | 125 | 0.8 | 0.8 | 10.4 |
| Compositionality I | 153 | 19.1 | 23.9 | 54.3 |
| Compositionality II | 15 | 13.3 | 100.0 | 68.1 |
| Subject Aliasing | 26 | 23.1 | 100.0 | 90.4 |
| Preservation | 178 | 99.4 | 99.4 | 99.4 |
| Relation Specificity | 128 | 21.0 | 28.8 | 55.6 |
| **Average, six criteria** | | | **58.8** | **63.0** |
| **Average, five with at least 20 cases** | | | **50.6** | **62.0** |

| Registered claim | Estimate, adjusted interval | Verdict |
|---|---|---|
| P1: echo earns more than half of ROME's average | echo − 0.5 × ROME: +27.3 [24.0, 30.9] on six, +19.6 [17.1, 22.2] on five | Holds |
| P2: echo matches ROME's average | ROME − echo: +4.2 [−2.2, 10.0] on six, +11.4 [7.4, 15.0] on five | **Fails** |
| P3: ROME beats echo on Logical Generalization, Compositionality I and Relation Specificity together | ROME − echo: +22.3 [18.0, 26.8] | Holds |

Intervals come from 10,000 bootstrap draws over edited subjects, at 1 − 0.05/3.

- **A high average is weak evidence of generalization on this split.** Most of it can be earned without reading the question.
- **Echo does not match ROME.** Over the five larger criteria ROME is clearly ahead, and that is enough to fail P2.
- **Preservation does not separate the arms here.** Under the benchmark code's rule an answer already in the prompt counts, so even an empty answer scores 99.4. Counting whole words of the answer alone, empty scores 0, echo 98.9 and ROME 91.6.
- **Compositionality II and Subject Aliasing mostly ask for the edited object itself**, so echo passes them by design. This shows what the criteria measure, not a weakness of ROME.
- **None of this was a surprise.** We registered all three verdicts as expected, from development data. Whole-word matching gives the same three.

## What was known before

- Empty and echo had been scored on the calibration cases before the rule was written. Echo averaged 58.9 on `recent`.
- Four of these cases had been edited in earlier checks of the runner, and part of their score table was displayed before the rule was frozen. The first three cases of each split are left out of the comparison. They stay in the anchor, whose rule is older.
- The first execution of the anchor run stopped when its parent application closed. The run was finished in sessions from the stored answers of the unedited model. The plan did not change, and the optimization log matched for all 55 edits the first execution had finished.

## Recount the results

From the repository root, with no model and no third-party packages:

```sh
python3 studies/null-controls/recount.py
```

It takes about six seconds. The script checks every file against both run manifests and the public registrations, recomputes the anchor decision, every rollback and repeat, all criterion scores and the bootstrap, and asserts the numbers on this page.

- [`cases.json`](evidence/cases.json) holds one row per edit: the RippleEdits case ID, the subject's Wikidata ID, whether the edit succeeded, and the share of tests each arm passes under both matching rules. The dataset calls the paper's Preservation criterion `Forgetfulness`, and so do these files.
- [`result.json`](evidence/result.json) and [`plan.json`](evidence/plan.json) are the comparison's own files, including tables for `random` and `popular`, which carry no verdict.
- `anchor-*.json` are the anchor run's summary, repeat checks, rollback hashes, runtime record and manifest.

The archive starts at per-case scores. The model's answers are not included, so this recount cannot check how each answer was matched.

## Limits

One model, one editor, one benchmark and one CPU run. These are calibration cases; the sealed test pool was not opened. The matching rule is that of the authors' code at commit [`54f3b88`](https://github.com/edenbiran/RippleEdits/tree/54f3b88af4895a3aacb580ec63ce7ae857185040), and we have not established which code produced the published tables. Other editors may separate from echo by more or less.

## What would change the conclusion?

An editor whose average on these cases is far above echo's would show that the average can separate methods. For the anchor, the answers behind the published popular row would show whether the 21-point gap in Relation Specificity comes from the cases, the code or our port.
