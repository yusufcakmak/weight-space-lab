# Reading a trained direction and repairing an answer

**Studies 22–24** · [Read on Medium](https://medium.com/@yusufcakmak/we-could-read-all-52-targets-we-still-couldnt-edit-them-safely-935b937b4c5b) · [Illustrated article on GitHub](ARTICLE.md) · [Recount the results](recount.py) · [Explore the six new target errors](../../experiments/lexicon-repair-check/regressions.csv)

**Both Qwen models identified all 52 trained codes.** The intervention also raised exact-answer accuracy on both. It broke two previously correct answers on 8B and seven on 4B. Only one model met the full context criterion. This is an internal replication on the same task with separately fitted directions.

![The 4B model identified 52 of 52 targets, gained 19 answers and lost seven.](readout.png)

The matrix shows panel B of the 4B model. Rows omit one direction at a time. Columns follow the corresponding codes in the same order. Each cell represents the average change in a first-token score across 12 unrelated prompts. Green means the score fell upon removal. The diagonal is visible even though the prompts ask about arithmetic and everyday knowledge. The two totals at left cover panels A and B together.

## What to reproduce

From the root of a checkout, run this **read-only CPU check** with Python 3.10+ and NumPy 1.22+.

```sh
python studies/read-vs-repair/recount.py
```

The script reads the archived measurements, checks file digests, recomputes the label matches, context effects, permutation comparisons and paired answer counts, and checks the exploratory split. It requires no model downloads. It relies on the saved token IDs and decoded strings. It cannot prove when files were sealed or regenerate the model outputs. The experiment folders preserve the original MLX scripts and local paths relative to a sibling workspace. Repeating inference requires the original checkpoints, tokenizers, dependencies and prior fits. Local hashes do not constitute external preregistration.

| Evidence | Qwen3-8B 4-bit · L30 | Qwen3.5-4B BF16 · L27 |
|---|---:|---:|
| Target ranked first on unrelated questions | 52/52 of 2,598 candidates | 52/52 of 3,338 candidates |
| Same check among 2,596 common candidates | 52/52 | 52/52 |
| Direct projection through the output head | 52/52 | 52/52 |
| Mean extra effect in matching context, A / B | 0.727 / 0.618 | 0.511 / **0.233** |
| Original 104 target prompts, native → fixed | 68 → 87 (+21, −2) | 69 → 81 (+19, −7) |
| Shuffled vector at the same length | 66/104 | 66/104 |
| Original token sequences after removal | 104/104 | 104/104 |
| Separate 104 target prompts, native → fixed | 70 → 89 (+20, −1) | 68 → 82 (+19, −5) |
| Separate 52 controls, native → fixed | 34 → 44 (+11, −1) | **37 → 37 (+6, −6)** |
| Controls with edited first token and native continuation | 45/52 (+11, −0) | 37/52 (+6, −6) |

Each panel used a constant, supervised vector at the final prompt position. Stored model weights were unchanged. A top-ranked code measures recovery of a **trained label**. The complete answer had to match the expected three letters after trimming whitespace and stop normally within six tokens. Labels recur across prompts and checkpoints. Treating each response as a new independent fact would overstate the evidence.

## Where replication stopped

![The net context effects exceeded 0.5 logits in three of the four panels.](context.png)

For each code, compare the effect of omitting its own direction with omitting each other direction, after subtracting the mean over the 26 code scores. Compare its two matching prompts to the 50 other language prompts. Both the matching effect and the extra effect had to average at least 0.5 logit in **each** panel, with at least 20 positive extra effects, positive means in both templates and conditional permutation p ≤ 0.005 for each contrast. On 4B panel B, 1.590 − 1.357 = 0.233. That panel missed the magnitude threshold even though none of the 99,999 random assignments matched its contrast. The label permutation test is conditional on exchangeability. It cannot establish generalization.

## Follow the evidence

| Record | Protocol | Results and answers |
|---|---|---|
| 22 · Omit one direction on 8B | [Criteria](../../experiments/lexicon-column-audit/protocol.md) | [Measurements](../../experiments/lexicon-column-audit/run1/columns.csv) · [Responses](../../experiments/lexicon-column-audit/run1/answers.csv) |
| 23 · Separate first token and continuation on 8B | [Criteria](../../experiments/lexicon-cache-crossover/protocol.md) | [Responses](../../experiments/lexicon-cache-crossover/run1/answers.csv) · [Batch sensitivity](../../experiments/lexicon-cache-crossover/batch1/comparison.csv) |
| 24 · Repeat both tests on 4B | [Criteria](../../experiments/lexicon-model-check/protocol.md) | [Paired comparison](../../experiments/lexicon-model-check/run1/matched.csv) · [Primary](../../experiments/lexicon-model-check/run1/answers.csv) · [Continuation](../../experiments/lexicon-model-check/cross/answers.csv) |
| Exploratory · Can context predict repairs? | [Analysis and caveats](../../experiments/lexicon-repair-check/) | [Counts](../../experiments/lexicon-repair-check/crosscheck.csv) · [By code](../../experiments/lexicon-repair-check/by_label.csv) |

![Repairs among initially incorrect responses, split by the earlier context effect.](../../experiments/lexicon-repair-check/context-and-repairs.png)

All six new target errors on separate templates fell in the higher half of the context score, across only four codes. These are distinct from the six new 4B control errors. We chose the split after seeing results. Testing a prospective rule for withholding an intervention requires fresh labels and a count of the useful repairs forgone.

The original study notes are in Turkish with English protocols. [Figure code](figures.py) writes the first two SVGs. Run [the renderer](render.cjs) from this directory with Node, Playwright and Chromium to export PNGs. The [exploratory code](../../experiments/lexicon-repair-check/analyze.py) produced the third chart.
