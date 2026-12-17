# What does one shared direction carry?

**Qwen3-8B, MLX 4-bit · 17 December 2026 · Follow-up to [Study 17](../../experiments/lexicon-replication/)**

One vector, added to the last prompt position for every enabled question, raised exact code generation from **20 to 43 of 52**. Which parts of that vector matter? We removed six learned columns at a time and measured the answer to the same question with its own column missing or present.

## Compare the same question twice

Sort the 26 columns by length and pair neighbors. In each comparison, select six pairs and remove one member of each pair for the left mixture. Remove the opposite members for the right mixture. Both mixtures keep the other 14 columns. Normalize both to the original write length. For each of the 12 affected languages, compare the two questions with its own column omitted and retained. Which mixture counts as retained depends on the question.

| Pair set | Sum of removed lengths, left / right | Omitted correct | Retained correct | Only omitted correct | Only retained correct |
|---|---:|---:|---:|---:|---:|
| 0 | 223.70 / 223.07 | 15/24 | 22/24 | 0 | 7 |
| 1 | 224.65 / 229.30 | 16/24 | 18/24 | 0 | 2 |
| 2 | 231.64 / 229.78 | 16/24 | 21/24 | 0 | 5 |

**All 14 disagreements favored retaining the relevant column.** They cover 12 distinct prompts and 10 languages. Two prompts recur. Each comparison swaps six columns simultaneously. The subsets overlap across comparisons, the length match is approximate and the mixtures also differ in orientation. These results support a language-specific contribution on familiar questions. A single-column causal effect remains unresolved.

## Counterexamples and controls

| Condition | Exact /52 | Gained vs full mean | Lost vs full mean | Secondary dual /52 |
|---|---:|---:|---:|---:|
| Original | 20 | 0 | 23 | 27 |
| Full mean | 43 | 0 | 0 | 43 |
| Isotropic draw r00 | 20 | 0 | 23 | 30 |
| Remove longest five | 40 | 0 | 3 | 44 |
| Remove longest six | 39 | 0 | 4 | 40 |
| Random six, 0 / 1 / 2 | 42 / 41 / 42 | 1 / 1 / 1 | 2 / 3 / 2 | 43 / 42 / 43 |
| Signed weights, 0 / 1 / 2 | 24 / 18 / 15 | 0 / 1 / 0 | 19 / 26 / 28 | 31 / 23 / 25 |
| Left, 0 / 1 / 2 | 40 / 44 / 40 | 0 / 1 / 0 | 3 / 0 / 3 | 43 / 45 / 42 |
| Right, 0 / 1 / 2 | 40 / 41 / 42 | 1 / 0 / 1 | 4 / 2 / 2 | 44 / 43 / 42 |

Removing the longest six lost two Sindhi answers, one Venda and one Tagalog. One of the four had been correct even before intervention. Across all 230,230 six-column subsets, the largest sum of lengths is unique. Random omissions cannot separate length from identity at this extreme. One mixture, left 1, gained Haitian C04 and reached 44/52. Selecting it after seeing this table would require another panel to evaluate it fairly.

All 52 B/D control outputs reproduced the original tokens, including the 29 original misses. The gate was off for these prompts. This measures bypass fidelity. The X/Y prompts were active and are reported separately. No new mapping or model family was tested here.

## What moved when the answer stayed wrong?

We scored each of the 26 single-token codes followed by EOS. For a candidate, add its first-token log probability and the log probability of stopping after that token. Subtract the expected candidate’s score from the strongest other candidate’s score. A positive gap favors a rival. Greedy generation remained unrestricted.

| Original → full mean | Questions | Median gap before | Median gap after | Gap decreased |
|---|---:|---:|---:|---:|
| Correct both times | 20 | −12.438 | −12.531 | 10 |
| Repaired | 23 | −10.938 | −10.750 | 14 |
| Different wrong answer | 3 | −4.250 | −6.625 | 3 |
| Same wrong answer | 6 | 1.063 | −0.750 | 5 |

Haitian A04 changed from `htk` to `hti`. The expected `hat` already ranked first among the 26 codes. On Chichewa C11, `nya` moved from third to first as generation changed from `csw` to `chi`. Five unchanged misses produced three lowercase letters and the sixth repeated `pa`. No previously correct target was lost with the full mean.

**The restricted score misses the main competition.** The expected code strictly beat all 25 alternatives on 46 prompts before and 50 after, with one additional tie after. Yet eight of the nine remaining wrong strings fell outside the 26-code list. A smaller gap cannot certify a repair. A better follow-up would include the open-vocabulary competitors and alternate tokenizations, fixed before a fresh test.

## Reproducibility and limitations

The [plan](plan.json) was hashed locally before inference. This is a retrospective study of known outcomes without an independent registration timestamp. The [records](records.json) contain token IDs, decoded text and both conditional log probabilities for every scored candidate on all 52 targets in both reference conditions. Prompts and keys are [here](../../experiments/lexicon-replication/questions.json) and [here](../../experiments/lexicon-replication/key.json). The public package supports a CPU recount. The runner is private. The records alone cannot independently validate the model logits.

```sh
python3 -B studies/direction-controls/recount.py
```

The script checks digests, prompt coverage, zero write, replay and the original token hashes. Panel arrays list correct, gained and lost against the full mean. Gap arrays list count, median before, median after and number decreasing. Matched arrays follow the four outcome columns above.

The intervention adds a vector of length 48.0613 to the layer 30 MLP down-projection output before the residual addition at the last prompt position. The 26 columns were fitted using supervised mappings. Every active mixture uses the same gate and length. For each PCG64 seed in the plan, draw six indices without replacement, then 26 independent standard normals for signed coefficients, then six binary choices for the paired sets. The isotropic control uses seed 170001 in 4,096 dimensions. We verified native and fixed tokens against the old archive and replayed native generation after removal. No checkpoint was rewritten.

Scoring requires the exact case-sensitive code after trimming and a normal stop within four tokens including EOS. We counted every prompt, including failures. Two requests per language and overlapping sets preclude treating these rows as independent samples. The study tests a temporary activation change on one small catalog. It does not demonstrate a general-purpose weight editor.
