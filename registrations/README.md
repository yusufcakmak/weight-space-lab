# Registrations

A registration is committed before the work it constrains. Each file fixes the inputs, rules and file digests of a later measurement, so the measurement can be checked against what was promised. A registration never holds test prompts, answers or case IDs.

## Phase 4 panels · 20 December 2026

[`phase4-panels-001.json`](phase4-panels-001.json) seals the test pool of the next weight-editing study. It is committed before any phase 5 method code.

**Sources.** The test pool draws on three benchmarks, each pinned by SHA-256:

- [CounterFact](https://rome.baulab.info/) from ROME.
- [MQuAKE-CF-3k-v2](https://github.com/princeton-nlp/MQuAKE) at commit `fb43dad`.
- [RippleEdits](https://github.com/edenbiran/RippleEdits) `popular`, `random` and `recent` at commit `54f3b88`.

The MQuAKE and RippleEdits files are also pinned by git blob hash.

**Identity and leakage.**

- Every edit case is clustered by subject entity across all three sources.
- A subject that appears in the test pool appears in no development or calibration case.
- CounterFact records already scored in [Calibration-001](../studies/calibration/) are retired. Any cluster that touches one cannot enter the test pool.
- Before the split, 100 pairs of similar names from different clusters were checked by hand. None named the same entity.

**Split.**

| Source | Test pool | Development | Calibration |
|---|---:|---:|---:|
| CounterFact | 8,032 | 3,095 | 3,290 |
| MQuAKE | 588 | 469 | 1,943 |
| RippleEdits popular | 438 | 208 | 239 |
| RippleEdits random | 990 | 448 | 484 |
| RippleEdits recent | 1,015 | 392 | 541 |

**Pool rules.**

- The pool holds 60% of each source's test-eligible cases.
- Clusters enter it in the order `sha256(seed | first case ID)`, after clusters that hold the earlier blind reserve.
- MQuAKE calibration is large because one cluster of 1,805 cases, built around hub subjects such as countries, is barred from the test pool and fell to calibration.

**Final test set.** For each source, the final test set is the shortest prefix of that order, in whole clusters, that reaches the size the power analysis fixes on development data. Later pool clusters are never used.

**What this lets anyone check.** When the final study is published, the released test files must hash to the `files` digests here. If they do, the test cases were fixed on 20 December 2026, before any method was designed. A local seal cannot prove that no one looked at the files. The commit date of this registration is the public part of the evidence.
