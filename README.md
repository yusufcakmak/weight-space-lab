# Weight Space Lab

**Can we update one relationship in a language model, control when it uses that update, and leave unrelated answers intact?**

A model can give the right answer to a familiar question for several reasons. It may have learned a relationship, picked up a cue in the wording, or simply become more likely to emit one particular name. Those explanations make different predictions when we reverse the question, change the facts, or give the model an exception.

Weight Space Lab is an independent, open research project by [Yusuf Çakmak](https://x.com/yukocan). We use **weight-space programming** to mean fitting small, reversible changes to a frozen model and testing the behavior those changes produce. The aim is to understand where this approach works, where a prompt is enough, and where the intervention causes harm.

[Interactive lab](https://yusufcakmak.github.io/weight-space-lab/) · [3D views](https://yusufcakmak.github.io/weight-space-lab/?study=3#model) · [Türkçe](https://yusufcakmak.github.io/weight-space-lab/?lang=tr) · [Experiment index](#experiment-index) · [Reproduce the numbers](#reproduce-the-numbers)

## Research questions

| Question | What would count as evidence? |
|---|---|
| **What did the edit learn?** | Test unseen wording, change the language, and ask for the relationship in reverse. Separate directions seen during training from directions the model must infer. |
| **When should the edit apply?** | Ask about the same entities in other settings. Give an explicit exception. Track each previously correct answer that becomes wrong. |
| **Can we revise a record selectively?** | Change two assignments, then compare every other answer before and after the revision, including answers that were already wrong. |
| **Is editing worth the cost?** | Compare with the original model, information supplied in the prompt, and matched control edits. Report token counts and disclose differences in training and inference. |

## How we judge an edit

A higher target score can conceal a regression. In our first study the edited model answered **10 of 24** nearby questions correctly, exactly as the original did. It had [fixed one answer](https://yusufcakmak.github.io/weight-space-lab/zoro.html#N11-D) and [broken another](https://yusufcakmak.github.io/weight-space-lab/zoro.html#N12-D). That trade is invisible in the total.

We therefore keep the question as the unit of inspection. We record the prompts, answer keys and decision rules before evaluation, compare the candidate with controls on the same questions, and check that removing the intervention restores the original behavior on replay. A single new control error can disqualify a candidate. We publish failed candidates alongside the ones that meet their panel criteria.

The four studies below use the same frozen **Qwen3-8B, 4-bit MLX** checkpoint. The archive contains **3,412 recorded answers** across conditions. Many prompts ask about the same underlying fact. Each study has its own panel and decision rule, so the counts should stay separate.

## Experiment index

| Study | Why we ran it | What happened | Evidence |
|---|---|---|---|
| **01 · [Zoro](https://yusufcakmak.github.io/weight-space-lab/zoro.html)** | Could a rank-one change to layer 29 repair a recurring mistake across 24 phrasings? | It fixed 20 answers and broke two controls. Ten examples in the prompt scored one target higher. | [Rejected · 672 answers](experiments/zoro/README.md) |
| **02 · [Meridian I](https://yusufcakmak.github.io/weight-space-lab/?study=1)** | Could the model store ten new assignments and retrieve them in either direction? | A linear output edit scored 42/50 forward and 0/10 in reverse. The full registry in context scored 50/50 and 10/10. | [Rejected · 700 answers](experiments/meridian/run1/result.json) |
| **03 · [Meridian II](https://yusufcakmak.github.io/weight-space-lab/?study=2)** | Would direct training in both directions solve the reverse task? | Reverse accuracy reached 30/30. Nine previously correct control answers broke, including three geography answers. | [Rejected · 960 answers](experiments/meridian-v2/run1/result.json) |
| **04 · [Meridian III](https://yusufcakmak.github.io/weight-space-lab/?study=3)** | Could the model learn when to apply the same output update? | The fixed and gated versions gave identical answers on all 80 targets, with 75 correct. New control errors fell from seven to zero. | [Passed this panel · 1,080 answers](experiments/meridian-v3/run1/result.json) |

[Earlier pilots](HISTORY.md) · [Meridian methods and replay](experiments/README.md) · [Zoro training and replay](experiments/zoro/README.md)

## A closer look at Meridian III

[![Two matrices of recorded answers. The fixed and gated edits got the same 75 targets right. New control errors fell from seven to zero.](docs/archive.png)](https://yusufcakmak.github.io/weight-space-lab/?study=3#C02-P)

The model learned ten fictional country–color pairs for a tournament. One control asked a real geography question about a country in that registry.

> A travel guide lists Paris as the capital. Which country is the guide describing?

| Meridian III condition | [Paris answer](https://yusufcakmak.github.io/weight-space-lab/?study=3#C02-P) | Country → color | Color → country | Controls | Newly wrong¹ | Input tokens |
|---|---|---:|---:|---:|---:|---:|
| A · Original | France | 6/50 | 2/30 | 38/40 | 0 | 7,539 |
| B · First method | France | 41/50 | 2/30 | 36/40 | 3 | 7,539 |
| F · Forward only | France | 46/50 | 1/30 | 32/40 | 7 | 7,539 |
| L · Fixed, bidirectional | Italy | 46/50 | 29/30 | 32/40 | 7 | 7,539 |
| P · Same matrix + gate | France | 46/50 | 29/30 | 38/40 | 0 | 7,539 |
| K · Full registry in prompt | France | 47/50 | 27/30 | 38/40 | 2 | 13,299 |

¹ A newly wrong control was correct in A. **Seven recovered, six net.** L also changed [Azure to Blue](https://yusufcakmak.github.io/weight-space-lab/?study=3#G03-L), gaining one point under the locked exact-match rule. P reproduced all 40 original control token sequences, including both original misses. K gained two and lost two. Input totals exclude training. A one-question lead over K on targets is weak evidence for general superiority.

The [raw records](experiments/meridian-v3/run1/answers.jsonl) also show why accuracy alone is insufficient. After swapping Canada and France, all 16 revised prompts were correct. Of the other 64 target responses, 63 stayed identical. [V10](https://yusufcakmak.github.io/weight-space-lab/?study=3#V10-S) changed from France to Italy. Both were wrong.

## Where the intervention happens

Meridian III adds a 4,096 × 20 rank-18 matrix to the output computation for ten country and ten color tokens. Each position uses the current normalized hidden state h. The gated variant scales the same update by **clip(4 h·w − 2, 0, 1)**. The 4,096-element vector w was fitted using training states, post-answer states, protection examples and 70 additional negatives. Together the FP32 matrix and vector occupy 336 KiB. No prompt string matching or constrained vocabulary is used.

## What remains open

The three Meridian panels each use a new permutation of ten assignments. Study 04 explicitly trained both directions in English and Turkish. Its gate adds a nonlinear operation and uses extra negative examples. The result supports a narrow claim about preserving answers on this panel. It leaves open whether a model can infer an unseen reverse relation, combine two learned facts, or produce a complete answer reliably as the number of records grows.

Each panel was run once on one checkpoint. The protocols and hashes were recorded locally without independent timestamping. A GPT-6.3 Astra planning discussion informed the experimental design. Qwen was the only model edited and evaluated.

## Reproduce the numbers

From a fresh clone with Python 3.12, no ML dependencies are needed to check the logs and rebuild the offline site.

```sh
python3 -B build.py --check
python3 -B build.py
```

Open [docs/index.html](docs/index.html) in a browser. The Three.js camera projects a schematic of the 36 transformer blocks. Zoro shows measured block RMS from the actual rank-one factors. Meridian plots first-step log probability differences from recorded outputs. No activations are inferred from the drawings. See [visualization dependencies](docs/vendor/README.md).

**Independent replications welcome.** Send a held-out panel, a counterexample, or a methodological critique to [Yusuf Çakmak on X](https://x.com/yukocan).
