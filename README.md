# Weight Space Lab

[Research by Yusuf Çakmak](https://yusufcakmak.github.io/weight-space-lab/author/) · [Nine findings and their limits](https://yusufcakmak.github.io/weight-space-lab/research/) · [Replicate a result](https://yusufcakmak.github.io/weight-space-lab/replicate/) · [Cite this repository](CITATION.cff)

**Can we fix one answer in a language model and predict which other answers will change?**

We’re building a framework for **weight-space programming**. The goal is to specify a correction, identify the answers that must stay intact, and decide whether a small change to an existing model is worth applying. If the change fails, we want to undo it and verify that the original behavior returns.

## [Can a second intervention finish the answer?](studies/span52/)

On Qwen3-8B, a second activation change raised exact answers on two-token language codes from **41/52 to 52/52**. Across the full panel, Span52 scored **99/104**. All 52 control responses stayed unchanged, including 30 errors. A dictionary using the same routing decisions scored **104/104** on targets.

[Inspect the comparison and its limits](studies/span52/) · [Recount ten experiments with Python](studies/span52/recount.py)

## [What is weight-space programming?](https://medium.com/@yusufcakmak/what-is-weight-space-programming-c0fc6eed8e7f)

In this illustrated guide, we write a rule that changes a model’s weights directly. Then we test what else changes when we use it.

1. **[Move one point](https://yusufcakmak.github.io/weight-space-lab/field-guide/#space).** Change one of two weights by hand, then build a [rank-one edit](https://yusufcakmak.github.io/weight-space-lab/field-guide/#rank).
2. **[Compare the methods](https://yusufcakmak.github.io/weight-space-lab/field-guide/#research-map).** See how editing relates to steering and fine-tuning, then follow [a gate’s decision](https://yusufcakmak.github.io/weight-space-lab/field-guide/#gate) on two nearly identical questions.
3. **[Predict the damage](https://yusufcakmak.github.io/weight-space-lab/field-guide/#matrix).** Explore the 26 × 26 map. Our shortlist included the largest score drop in 17 of 26 runs. A [retrospective check](https://yusufcakmak.github.io/weight-space-lab/field-guide/#forecast) found it covered only 18 of 81 newly wrong answers across runs.

[Read on Medium](https://medium.com/@yusufcakmak/what-is-weight-space-programming-c0fc6eed8e7f) · [Explore the interactive guide](https://yusufcakmak.github.io/weight-space-lab/field-guide/) · [Download the PDF](https://yusufcakmak.github.io/weight-space-lab/field-guide/Weight-Space-Programming.pdf) · [Recount the results](docs/field-guide/)

## Why we check every answer

In [Study 17](experiments/lexicon-replication/), we asked Qwen3.5-4B for a language code, then changed one word to ask about the other language in the same question. Two interventions answered all **52 target questions** correctly. Applying the change every time broke **31 of 40** previously correct controls. Checking which language the question asked for preserved all 40.

[![Study 17 on Qwen3.5-4B. Both methods scored 52/52 on targets. Controls scored 9/52 with the change always on and 40/52 with a gate. Each square represents a recorded answer.](docs/study-17/figure-matrix.png)](https://yusufcakmak.github.io/weight-space-lab/study-17/)

**[Which parts of a shared vector matter?](studies/direction-controls/)** On Qwen3-8B, the original 20/52 and shared-vector 43/52 both repeated. In three paired omission checks, all 14 disagreements favored keeping the relevant language column. They cover 12 prompts from 10 languages. [See where ranking the correct code still failed to produce it.](studies/direction-controls/#what-moved-when-the-answer-stayed-wrong)

**[Paired scope audit](studies/scope-audit/)** · In a follow-up with 26 new pairs, the gate preserved all 17 previously correct controls. A lookup using the same selector matched all 52 gated answers. [Download 936 outputs and recount scripts](https://zenodo.org/records/25328152) · DOI `10.5281/zenodo.25328152`

## Explore the work

| Start here | What you’ll find |
|---|---|
| [Interactive lab ↗](https://yusufcakmak.github.io/weight-space-lab/) | Pick an experiment, inspect a question before and after an edit, and see where the intervention acts in a model diagram. |
| [Research archive](studies/) | Follow the questions behind the experiments, compare competing explanations, and see which findings held up on new tests. |
| [Experiment files](experiments/) | Open individual study folders for protocols, code, and saved responses. Start with [Atlas Margin’s replay records](experiments/atlas-margin/run1/replay.json) to check what happened after removal. |

## What we’ve learned

We test reversible weight updates and temporary changes to model activations. We score complete answers and count repairs and losses separately.

- **Limiting drift.** On 64 fictional routes, [Atlas Margin](experiments/atlas-margin/) reduced the average shift in service scores by **52.4%** versus an unconstrained edit. Seven route answers improved and two broke. Removing the edit restored the original token sequences on all 144 prompts.
- **Predicting harm.** In a replay across two Qwen checkpoints, [Balance](studies/balance/) flagged **61 of 62** regressions while retaining all 117 repairs. Only 61 of 832 warnings identified a regression. A simpler rule matched those totals.

## Can one method work across model families?

In [Reserve](studies/reserve/), we edited one time zone at a time and asked for its country code in two ways.

| Model | Original | Raw edit | Protected edit | Other correct answers lost, raw → protected |
|---|---:|---:|---:|---:|
| Qwen3.5-4B | 20/24 | 24/24 | **24/24** | 3 → 0 |
| SmolLM2-360M | 0/24 | 12/24 | **0/24** | 7 → 0 |

Qwen’s four repairs covered two locations. A simpler projection matched its target score. SmolLM2 lost every repair under protection. **The open challenge is to preserve useful corrections across model families.** Each of the 12 edits reused the same 24 control questions, so the comparisons are correlated.

Run `python3 studies/reserve/recount.py` from the repository root to check the [saved answers](studies/reserve/records.json) without loading a model.

Independent research by [Yusuf Çakmak](https://x.com/yukocan). [Report a replication or counterexample](https://github.com/yusufcakmak/weight-space-lab/issues/new?template=replication.md). For a specific result, cite the individual study and its evidence revision.
