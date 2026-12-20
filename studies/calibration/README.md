# Calibration · Does our harness reproduce a published editing result?

**Our pipeline reproduces both GPT-2 XL rows of ROME's CounterFact table within the tolerances we fixed before measurement.** On 7,419 of the paper's 7,500 records, the unedited model lands within 0.95 points of the paper on all six probability metrics. Across 400 seeded ROME edits, every 90% interval of (ours − paper) lies inside its equivalence margin. Every edit was rolled back, and all parameters matched their starting hash at the end of the run.

This is a check of the measuring instrument, not a new result about model editing. It is the condition we set before making editing claims of our own.

[Recount the results](#recount-the-results) · [Inspect the scores](evidence/arm-b.json) · [Deviation B1](#deviation-b1--verifier-key-order) · [Limits](#limits)

## Result

| Metric | Unedited, ours | Paper | ROME, ours | Paper | ROME 90% interval of (ours − paper) | Margin |
|---|---:|---:|---:|---:|---:|---:|
| Efficacy score ES | 22.12 | 22.2 | 99.75 | 100.0 | [−0.66, +0.16] | ±2 |
| Efficacy magnitude EM | −4.85 | −4.8 | 97.65 | 97.9 | [−1.07, +0.58] | ±4 |
| Paraphrase score PS | 24.65 | 24.7 | 95.50 | 96.4 | [−2.37, +0.57] | ±4 |
| Paraphrase magnitude PM | −4.05 | −5.0 | 62.05 | 62.7 | [−3.69, +2.38] | ±6 |
| Neighborhood score NS | 78.21 | 78.1 | 75.30 | 75.4 | [−2.47, +2.27] | ±4 |
| Neighborhood magnitude NM | 5.07 | 5.0 | 4.72 | 4.2 | [−0.28, +1.32] | ±2 |
| Harmonic score S | 30.44 | 30.5 | 88.82 | 89.2 | | |

Paper values are from [ROME](https://arxiv.org/abs/2202.05262), Table 4, CounterFact, GPT-2 XL. Unedited: 7,419 records, every metric within the frozen ±1.5-point tolerance. The largest gap is PM at +0.95. ROME: 400 records, each 90% interval inside the frozen margin. The widest interval relative to its margin is PS, reaching −2.37 against a lower bound of −4.

**The edit effect on the same 400 records.** Before editing, these records score ES 22.25, PS 23.62 and NS 78.42. After one ROME edit each, they score ES 99.75, PS 95.50 and NS 75.30. The edit makes the new fact win on its own prompt in 399 of 400 records. Unrelated neighbor prompts keep the true answer 3.1 points less often than before.

**Rollback.** For every one of the 400 edits, only the layer-17 `mlp.c_proj` weight changed, and its hash after restoration equals the original. Every 20th record was also scored before its edit. All 20 of those scores equal the arm A scores exactly. The hash over all parameters is the same before and after the run, and so is the checkpoint file.

## Protocol

- **Reference.** The released ROME code at commit [`0874014`](https://github.com/kmeng01/rome/tree/0874014cd9837e4365f3e6f3c71400ef11509e04): `test_batch_prediction` for scoring, the pinned `gpt2-xl` hyperparameters, and the author-supplied Wikipedia second moment for layer 17. The released code runs on CUDA. Ours is a CPU FP32 port, which is why the margins allow for arithmetic differences.
- **Plans before inference.** Arm A, plan `e429f086…39c18ce`, fixed the records, the scorer, the aggregation and the ±1.5-point tolerance. Arm B, plan `9ba4e00a…737e52a`, was frozen only after arm A had passed. It fixes the 400-record sample, the edit protocol and the equivalence margins, and names the verified arm A run by its manifest digest. These records are local, not independent timestamps.
- **Records.** The paper uses CounterFact positions 0–7,499. We excluded 81 of them: positions 0–10, used by our earlier ROME pilots, and 70 positions reserved for later studies. Arm B draws 400 of the remaining 7,419 records with seed 20261219.
- **Scoring.** Each candidate's score is its mean negative log-likelihood per target token. Rewrite and paraphrase prompts succeed when the new object is more likely, and neighbor prompts when the true object is. Magnitudes use per-token geometric-mean probabilities. Scores are averaged over a record's 1 rewrite, 2 paraphrase and 10 neighbor prompts, then across records. S is the harmonic mean of ES, PS and NS.
- **Acceptance.** Arm A: each metric within 1.5 points of the paper. Arm B: two one-sided tests, with each metric's 90% record-level interval of (ours − paper) inside ±2 for ES and NM, ±4 for EM, PS and NS, and ±6 for PM.
- **Runs.** Arm A: 7,390 s for 7,419 records on CPU. Every 20th record with one-token candidates was rescored through the last-position log-softmax, and all 371 agreed within 0.003 (largest gap 1.1·10⁻⁵). Arm B: 11,655 s for 400 edits, one at a time, each from the pristine weights.

## Deviation B1 · verifier key order

The run itself completed as planned. Its final verification step then stopped on a bug in our verifier, not in the measurement. The frozen verifier expected the records in the score files in sample order. The framework writes JSON with sorted keys, so the records are stored in string order, and that check fails on every complete run. The preflight did not call the verifier, and the tests did not run it on a full run, so the bug surfaced only after all 400 edits and every output file had been written.

We left the measurement code, the plan and the run files unchanged. A separate corrected verifier repeats every check and replaces only the two order checks. Both score files must hold exactly the 400 sampled records, and the edit order, saved as each edit happened, must equal the sample. It also checks that the pre-edit checks cover every 20th record. The fix and its tests passed before we read the arm B results. The tests reject reordered edits, a missing record and a changed score. The recount below makes the same checks independently.

## Recount the results

From the repository root with Python 3.10 or later, run

```sh
python3 studies/calibration/recount.py
```

The script uses only the standard library and needs no model. In this order, it:

1. checks the [SHA-256 digests](evidence/SHA256SUMS);
2. rebuilds the exact bytes of the verified run files and checks them against the run manifests;
3. rederives the eligible records and the seeded arm B sample;
4. checks every rollback and every pre-edit check;
5. recomputes all metrics and both acceptance rules, compares them with the run's own summaries up to floating-point roundoff, and asserts every number on this page.

Add `--counterfact path/to/counterfact.json` to also rebuild the scored prompts from [CounterFact](https://rome.baulab.info/data/dsets/counterfact.json) and check them against the digests both plans froze.

- [`arm-a.json`](evidence/arm-a.json) maps each record to 13 pairs of (new, true) mean NLL on the unedited model, in prompt order. The values are float32 and are written as the shortest decimals that round-trip.
- [`arm-b.json`](evidence/arm-b.json) holds the same pairs after each record's ROME edit.
- [`audit.json`](evidence/audit.json) holds the hash of the target tensor before, during and after each edit, the edit norm, the time taken, and the 20 pre-edit checks.
- [`summary-a.json`](evidence/summary-a.json) and [`summary-b.json`](evidence/summary-b.json) are the summaries the two runs wrote, with the acceptance decisions.
- [`run.json`](evidence/run.json) records:
  - the reference rows, pins and record sets;
  - the sample, edit order and acceptance rules;
  - the hyperparameters and context templates;
  - both run manifests and the runtime records.

CounterFact prompts are not redistributed. The recount identifies them by case ID and by the SHA-256 of the dataset file.

## Limits

One checkpoint, one editor, one CPU run, and probability metrics only. Generation metrics, GE and RS, were not calibrated. A match shows that our harness reproduces a published measurement. It does not show that ROME's edits are useful. It says nothing about generation quality, and it does not calibrate MEMIT or batch editing. The 400-record sample yields wider intervals than the paper's 7,500. We fixed the margins with that in mind before the run.

## What would change the conclusion?

A recount that rebuilds different bytes from these files, or a CUDA run of the released code on the same 400 records that falls outside the margins. Either would point to a difference in our port rather than in ROME.
