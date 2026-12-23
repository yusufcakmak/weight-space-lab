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

## Phase 4 RippleEdits anchor, second attempt · 21 December 2026

[`phase4-anchor-002.json`](phase4-anchor-002.json) fixes a second attempt to reproduce the RippleEdits GPT-2 XL ROME rows (Cohen et al., TACL 2024, Tables 3–5). It is committed before the run.

**The first attempt failed and stays failed.** It used 200 development cases per split and the paper's rules. Recent held; random had no Compositionality II case; popular missed the average by 14.8 points, with Preservation resting on 5 cases.

**What this attempt changes.**

- **Data.** Every RippleEdits calibration case, with 541 recent, 484 random and 239 popular cases. Both attempts used development and calibration prompt text to build relation templates. The first attempt ran no inference on calibration cases. This corrects the earlier wording “never touched” (21 December 2026). The registered JSON is unchanged.
- **Rules.** Those of the authors' evaluation code at commit `54f3b88`: generation to the prompt's character count plus 30 tokens, and matching on the prompt plus the continuation, for condition queries too.
- **Cell size.** A criterion counts only with at least 20 succeeded-edit cases. A split needs at least three such criteria. Otherwise it is not assessable, and the anchor does not hold.

**What it keeps.** The paper's values and the tolerances: our mean over the scored criteria within 10 points of the paper's mean over the same criteria, and at least two thirds of them within 15 points. With six criteria this is the first attempt's 4 of 6. The anchor holds only if all three splits pass.

**What anyone can check.** The published result must come from a plan whose SHA-256 is `plan_sha256` here, run by the framework commit named here.

**Outcome, 23 December 2026: failed.** Recent and random passed. Popular was 10.51 points from the paper's mean, against the limit of 10. [Result and recount](../studies/null-controls/).

## Null controls on the RippleEdits anchor · 22 December 2026

[`null-controls-001.json`](null-controls-001.json) fixes how two controls are compared with ROME on the anchor run above. It is committed before the anchor's remaining 735 edits are made.

**Question.** How much of ROME's RippleEdits score can a rule earn that never reads the question? The **empty** control answers nothing. The **echo** control repeats the edited object for every query.

**Rule.** The primary split is `recent`. All arms use the cases whose ROME edit succeeded, the same executed tests and the authors' matching rule. Averages are taken over all six criteria and over those with at least 20 cases. Intervals come from a bootstrap over edited subjects at 1 − 0.05/3.

| Claim | Holds if |
|---|---|
| P1: echo earns more than half of ROME's average | The lower bound of echo − 0.5 × ROME is above 0 in both averages |
| P2: echo matches ROME's average | The upper bound of ROME − echo is below 5 points in both averages |
| P3: ROME beats echo on the open criteria (Logical Generalization, Compositionality I, Relation Specificity) | The lower bound of ROME − echo is above 0 |

P2 fails if ROME's lower bound is above 0 in either average. If P1 fails, we drop the claim that these averages mostly reward repetition.

**What we already knew.**

- Empty and echo were scored on the calibration cases before this rule was written. Echo averaged 58.9 on `recent`.
- On development data the frozen code gives P1 holds, P2 fails and P3 ROME separates. We expect the same here.
- Four calibration cases, one of them `recent`, had already been edited in checks of the runner, and part of their score table was displayed before the rule was frozen. The first three cases of each split are therefore left out of this comparison. They stay in the anchor, whose rule was registered earlier.

**The anchor's execution.** The first execution stopped when its parent application closed, after it had started 56 edits. No edited answer was stored or read. The plan and its SHA-256 are unchanged. The run continues in resumable sessions and reuses the 9,854 stored continuations of the unedited model, after a repeat check in a new process.

**Outcome, 23 December 2026.** P1 holds, P2 fails and P3 holds, as expected above. The anchor failed, so the comparison describes our ROME runs and not the published table. [Result and recount](../studies/null-controls/).
