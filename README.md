# Weight Space Lab

**When does a model edit help, and what else changes?** Four experiments on a frozen Qwen3-8B checkpoint trace the path from a rank-one edit that broke two controls to a learned gate that avoided seven regressions on one synthetic panel.

[Explore 3,412 answers](https://yusufcakmak.github.io/weight-space-lab/) · [3D model views](https://yusufcakmak.github.io/weight-space-lab/?study=3#model) · [Türkçe](https://yusufcakmak.github.io/weight-space-lab/?lang=tr) · [Contact Yusuf Çakmak](https://x.com/yukocan)

[![The fixed and gated edits got the same 75 targets right. New control errors fell from seven to zero.](docs/archive.png)](https://yusufcakmak.github.io/weight-space-lab/?study=3#C02-P)

## Experiment index

Each row links to an interactive replay and the corresponding evidence. Panels have different questions. The answer count includes all conditions and is **not an independent sample size**.

| Study | Intervention and result | Decision | Recorded answers |
|---|---|---|---:|
| [04 · Meridian III](https://yusufcakmak.github.io/weight-space-lab/?study=3) | Same output matrix, with and without a learned gate. Both scored 75/80. New control errors fell from seven to zero. | [Passed this panel](experiments/meridian-v3/run1/result.json) | 1,080 |
| [03 · Meridian II](https://yusufcakmak.github.io/weight-space-lab/?study=2) | Direct reverse training reached 30/30 in reverse. Nine previously correct controls broke. | [Rejected](experiments/meridian-v2/run1/result.json) | 960 |
| [02 · Meridian I](https://yusufcakmak.github.io/weight-space-lab/?study=1) | Editing ten color scores reached 42/50 forward and 0/10 in reverse. A full registry in context scored 50/50 and 10/10. | [Rejected](experiments/meridian/run1/result.json) | 700 |
| [01 · Zoro](https://yusufcakmak.github.io/weight-space-lab/zoro.html) | A rank-one attention edit fixed 20 paraphrases of one fact and broke two controls. | [Rejected](experiments/zoro/README.md) | 672 |

[Earlier pilots](HISTORY.md) · [Meridian methods and replay](experiments/README.md) · [Zoro training and replay](experiments/zoro/README.md)

## The comparison that matters

A travel guide lists Paris as the capital. Which country is the guide describing?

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

## What was actually edited?

Meridian III adds a 4,096 × 20 rank-18 matrix to the output computation for ten country and ten color tokens. Each position uses the current normalized hidden state h. The gated variant scales the same update by **clip(4 h·w − 2, 0, 1)**. The 4,096-element vector w was fitted using training states, post-answer states, protection examples and 70 additional negatives. Together the FP32 matrix and vector occupy 336 KiB. No prompt string matching or constrained vocabulary is used.

The three Meridian studies use separate permutations of ten fictional assignments. Study 04 trained both directions and both languages. It tests held-out phrasings of familiar pairs. The gate adds a nonlinear operation. These data do not establish spontaneous reversal, general-purpose memory, or safety outside the panel. Scores come from one checkpoint and one run per panel. The protocols and hashes were recorded locally without independent timestamping. The design drew on a GPT-6.3 Astra discussion. **Qwen alone was edited and evaluated.**

## Reproduce the numbers

From a fresh clone with Python 3.12, no ML dependencies are needed to check the logs and rebuild the offline site.

```sh
python3 -B build.py --check
python3 -B build.py
```

Open [docs/index.html](docs/index.html) in a browser. The Three.js camera projects a schematic of the 36 transformer blocks. Zoro shows measured block RMS from the actual rank-one factors. Meridian plots first-step log probability differences from recorded outputs. No activations are inferred from the drawings. See [visualization dependencies](docs/vendor/README.md).

**Independent replications welcome.** Send a held-out panel, a counterexample, or a methodological critique to [Yusuf Çakmak on X](https://x.com/yukocan).
