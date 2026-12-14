# Meridian Cup · methods and evidence

Each study uses a separate fictional registry and previously unused test wording. Each country appears once in each question template. The model sees a common instruction to answer briefly in English. We use greedy decoding with thinking off, 16 tokens, normal termination and exact normalized aliases. Controls cover temporary overrides, geography, a separate event and general questions. A, K, Z and H denote the original model, the original registry in the prompt, a zero update and a cyclic permutation of update columns. S swaps Canada and France by exchanging the corresponding columns globally.

| Study | Data and code | Locked protocol (Turkish) | Evidence | Interpretation |
|---|---|---|---|---|
| I | [Fit and run](meridian/test.py) | [Rules](meridian/protocol.md) | [Answers](meridian/run1/answers.jsonl) | [Report](meridian/RESULTS.md) |
| II | [Fit and run](meridian-v2/test.py) | [Rules](meridian-v2/protocol.md) | [Answers](meridian-v2/run1/answers.jsonl) | [Report](meridian-v2/RESULTS.md) |
| III | [Fit and run](meridian-v3/test.py) | [Rules](meridian-v3/protocol.md) | [Answers](meridian-v3/run1/answers.jsonl) | [Report](meridian-v3/RESULTS.md) |

**I.** Eight English templates per country train the forward mapping. Ridge regression fits ten centered targets, with zero targets on post-answer states and 60 protection examples. U omits the latter. P missed the full-registry baseline by eight questions, beyond the permitted five. The revision changed two color columns, a rank-one difference.

**II.** B repeats that recipe on new pairs. F has 160 forward examples in English and Turkish, stronger target scores and 120 protection prompts. P adds 140 reverse examples and ten country output rows. It scored 77/80 but lost two overrides, three capital questions and four general questions. S updated all 16 answers correctly. Eight control losses remained.

**III.** L repeats the bidirectional method on a fresh panel. P adds a gate learned from 300 teaching states, 300 post-answer states, 120 protection inputs and 70 additional negatives. S changes both directions with a rank-two matrix difference. H uses the same gate. L and P had identical token sequences across all 80 targets. On controls, P matched all original responses but one first-step score vector changed. The 14 checks in [result.json](meridian-v3/run1/result.json) apply to this panel alone.

## Replaying on Apple Silicon

For score verification only, run `python3 -B build.py --check` from the repository root. To repeat inference, use Python 3.12 on Apple Silicon with Metal and a local [MLX Qwen3-8B 4-bit checkpoint](https://huggingface.co/mlx-community/Qwen3-8B-4bit/tree/545dc4251c05440727734bcd94334791f6ab0192) matching the model and tokenizer digests in the study's run1/seal.json. The sealed scripts expect a sibling directory named wsp-lab, a shared lock file wsp-lab/.model-run.lock and the checkpoint at wsp-lab/models/qwen3-8b-mlx-4bit. With that layout already present, run from the repository root in an isolated Python environment.

```sh
python3 -m pip install -r experiments/zoro/requirements.txt numpy==2.5.4
touch ../wsp-lab/.model-run.lock
cd experiments/meridian-v3
python3 -B test.py 2
python3 -B score.py 2
python3 -B audit.py 2 > run2/audit.json
python3 -B report.py 2
```

Choose an unused number. The run uses one offline process with a 10 GiB MLX limit, a 4 GiB free space check and a 1,200-second timeout. The original checkpoint stays frozen. Each matrix is fitted again in memory. Differences in numerics and token ties may affect a replay. The local Turkish reports include the original lab's Python path. Their optional browser test needs Playwright and Chromium. Use the site for the English explorer. Reusing these public panels tests reproducibility, not independent generalization.
