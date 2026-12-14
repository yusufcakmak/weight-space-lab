# Experiment 01 · Editing one fact

[Explore 672 recorded answers](https://yusufcakmak.github.io/weight-space-lab/zoro.html) · [Türkçe](https://yusufcakmak.github.io/weight-space-lab/zoro.html?lang=tr) · [Earlier experiments](../../HISTORY.md)

[![One edit. 20 fixes. 2 new errors. A surface derived from the layer 29 update.](../../docs/cover.png)](https://yusufcakmak.github.io/weight-space-lab/zoro.html)

**Can a small edit fix one recurring answer without disrupting others?** The supervised rank-one adapter changed 20 wrong answers to Zoro across 24 phrasings of one fact. It also changed [Sanji to Zoro](https://yusufcakmak.github.io/weight-space-lab/zoro.html#N12-D) and [Saturn to Jupiter](https://yusufcakmak.github.io/weight-space-lab/zoro.html#F09-D). We rejected this candidate. An unmodified model with the ten teaching examples in context got one more target right.

## Experiment 01 · Qwen3-8B, 4-bit MLX

Each accuracy column covers 24 questions. The last two columns count tokens across the 72 main prompts. Output includes reasoning and stop tokens when present.

| Condition | Target | Nearby | Unrelated | Input | Output |
|---|---:|---:|---:|---:|---:|
| A · Original | 2 | 10 | 22 | 5,701 | 227 |
| D · Frozen edit | 22 | 10 | 21 | 5,701 | 227 |
| B · Context | 1 | 12 | 20 | 9,085 | 236 |
| C · Context + thinking | 15 | 18 | 24 | 8,797 | 39,072 |
| F10 · Ten examples | 23 | 13 | 23 | 50,197 | 224 |
| E1 · Random | 2 | 10 | 21 | 5,701 | 227 |
| E2 · Random | 2 | 9 | 22 | 5,701 | 226 |
| E3 · Random | 2 | 9 | 21 | 5,701 | 225 |
| Z · Zero update | 2 | 10 | 22 | 5,701 | 227 |

The unchanged nearby total hides a trade. [N11](https://yusufcakmak.github.io/weight-space-lab/zoro.html#N11-D) improved, while [N12](https://yusufcakmak.github.io/weight-space-lab/zoro.html#N12-D) regressed. Among the 32 originally correct controls, 30 stayed correct. E1 and E3 also lost F09. A new wrong planet alone is weak evidence of a mechanism specific to Zoro.

## Inspect locally

Open [docs/zoro.html](../../docs/zoro.html) directly in a browser. The page runs offline. Each dot represents the root mean square of an actual 64 × 64 block of the **update** to the attention output projection. Magnitude discards sign. All four surfaces share a linear scale with a nonzero floor. Select a control or drag to turn the plot. The page replays logged answers and does no browser inference.

With Python 3.12 and no extra packages, run these commands from the repository root.

```sh
python3 -B build.py --check
python3 -B build.py
```

The first command verifies public file hashes, the panel, exact scores, key regressions, factor norms and generated site data. The second regenerates docs/data.js. [Answers](answers.jsonl) include verbatim final text, stop reason and token counts. Reasoning traces and base weights are excluded. [Audit data](audit.json) distinguishes the original private log hash from the public answers hash. Hashes are consistency checks, without independent timestamping.

## Replay inference on Apple Silicon

Use an existing local [MLX Qwen3-8B 4-bit](https://huggingface.co/mlx-community/Qwen3-8B-4bit/tree/545dc4251c05440727734bcd94334791f6ab0192) checkpoint matching the audit hash. The replay uses the frozen adapter. It does not retrain it. From the repository root, in a Python 3.12 environment with Metal access, use a fresh run name.

```sh
python3 -m pip install -r experiments/zoro/requirements.txt
python3 -B experiments/zoro/replay.py /path/to/local/qwen3-8b-mlx-4bit run2
```

The portable runner checks the model, input files and serialized prompts before inference. It writes a new local run directory. Allow 10 GiB MLX memory and over 4 GiB of free storage. The wall clock cap is 1,200 seconds. The reported run used the original lab paths. Its historical question archive is summarized in the audit and excluded from the portable replay. Different MLX versions or batch behavior can change sampled outputs. A repeat on this consumed panel is a reproducibility check.

## Design and limitations

- **Training.** The original supervised experiment trained two 4,096-element LoRA factors at zero-based layer 29 of 36, self-attention o_proj, rank 1, scale 1. Four target examples used answer cross-entropy including EOS. Six preservation examples used full-vocabulary KL from the base distribution at teacher-forced answer positions. We cycled one example per group for 50 Adam steps at 0.001, seed 893001, gradient norm cap 1 and update Frobenius norm cap 1. We kept the final step. The original checkpoint remained frozen. The ten examples are [here](open-data.json).
- **Controls.** A, D, Z and the three random directions share identical prompts. Random Gaussian factors match rank and factor norms, with different maximum absolute elements. The ten-example condition sees the same supervised examples as text, including Zoro. It has no access to held-out answer keys. Its information differs from training with guard distributions.
- **Scoring.** The [fixed protocol in Turkish](protocol.md) and [scorer](score.py) require normal termination and an exact normalized final alias. Non-thinking runs use greedy decoding capped at 64 tokens, or 128 for explanations. C uses the stronger B context, temperature 0.6, top-p 0.95, top-k 20, a single batch seed of 291214 and up to 2,048 tokens. C reached the token limit on T09. All other generations terminated normally. Unequal prompts, sampling and batching prevent direct speed claims.
- **Decision.** The edit needed to beat A, exceed B and the best sham by at least six targets, match or exceed C and produce zero new control errors. Two direct losses vetoed it. All 76 zero-update outputs matched token for token and four post-removal replays matched. The model and candidate file hashes stayed unchanged.
- **Long answers.** Four extra prompts × six conditions add 24 answers to the 648 main observations. Manual review marked S01 and S02 correct, S03 as correct core with questionable extra claims, and S04 wrong across those six conditions. On S04 all six chose Kuina. The format and the question both changed. These judgments are separate from the primary scores.
- **Scope.** We compared 76 questions with 363 distinct historical prompts from 34 files. No exact duplicates appeared. One author knew the earlier results and there was no independent blind review. The 24 target prompts test one identity relation. This study cannot establish broad generalization, a knowledge location or training-free editing.

The experiment design drew on a GPT-6.3 Astra planning session. All measured generations and weight interventions used Qwen. Background sources include the [Qwen model card](https://huggingface.co/Qwen/Qwen3-8B), [Bandai Namco crew guide](https://www.bandainamcoent.com/news/one-piece-odyssey-straw-hat-crew), [Sanji profile](https://one-piece.com/character/sanji/index.html) and [NASA Saturn facts](https://science.nasa.gov/saturn/facts/).
