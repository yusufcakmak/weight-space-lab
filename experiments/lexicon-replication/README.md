# Study 17 · Identical target scores, different side effects

[English article](https://yusufcakmak.github.io/weight-space-lab/study-17/article.html) · [Bilingual explorer](https://yusufcakmak.github.io/weight-space-lab/study-17/) · [All scored cases](run1/comparison.csv) · [Prespecified criteria](protocol.md)

**16 December 2026 · [Follow-up with new prompts](../../studies/scope-audit/).** The main target panel contains one fitted language per question. A rule that always chooses that name can solve the target panel while failing every reversed control. Among the 31 new 4B errors on the original controls, just one returned the other language’s code. Another 26 returned a different fitted code and four fell outside the fitted set. The original results and thresholds below are unchanged.

Both models met the absolute primary threshold and the separate two-target threshold. Neither met the criterion for an improvement over G or a specific advantage over the equal-magnitude D. This is an internal, supervised replication. The results do not establish a generally safe update or a benefit over lookup.

| Primary result | Qwen3-8B 4-bit | Qwen3.5-4B BF16 |
|---|---:|---:|
| Native → W targets | 20 → 51 / 52 | 33 → 52 / 52 |
| Target repairs / losses | 31 / 0 | 19 / 0 |
| Complete mappings, native → W | 4 → 25 / 26 | 16 → 26 / 26 |
| Correct controls, native and W | 23 / 52 | 40 / 52 |
| New control losses, W | 0 / 23 | 0 / 40 |
| New control losses, U always on | 2 / 23 | 31 / 40 |
| Control repairs, U always on | 1 | 0 |
| Both target and paired control correct, W | 22 / 52 | 40 / 52 |
| All four primary answers correct, W | 7 / 26 | 19 / 26 |
| Separate dual panel, W | 52 / 52 | 52 / 52 |
| Dual pairs complete, W | 26 / 26 | 26 / 26 |

### All primary and stress test conditions

| Condition | 8B target | 8B control | 8B dual | 4B target | 4B control | 4B dual |
|---|---:|---:|---:|---:|---:|---:|
| N | 20 | 23 | 27 | 33 | 40 | 34 |
| G | 50 | 23 | 51 | 52 | 40 | 52 |
| F | 50 | 23 | 51 | 52 | 40 | 52 |
| D | 51 | 23 | 52 | 52 | 40 | 52 |
| W | 51 | 23 | 52 | 52 | 40 | 52 |
| U | 51 | 22 | 52 | 52 | 9 | 52 |
| H | 20 | 23 | 27 | 31 | 40 | 32 |
| R | 51 | 23 | 52 | 52 | 40 | 52 |
| C | 50 | 23 | 50 | 50 | 40 | 50 |
| L | 52 | 23 | 52 | 52 | 40 | 52 |

Each column has 52 requests. The W versus G comparison on complete mappings had 1 win, 0 losses and 25 ties on 8B, then 0 wins, 0 losses and 26 ties on 4B. W versus D had all 26 ties on both. All four two-sided exact sign diagnostics equal 1. These results do not demonstrate equivalence. With 24 and 26 complete mappings for G, the six-mapping superiority requirement was unreachable given the observed ceiling. We kept the original rule. The primary absolute milestone and these superiority rules are distinct.

The unchanged selector identified the requested name in all 156 cases per checkpoint. It allowed every target and dual request, and disabled the edit on all 52 controls. W therefore reproduces the native control outputs by construction on this panel. U tests the counterfactual of applying the same write on every request. U loses 31 native-correct control answers across 18 control languages on 4B, 16 in the gallery and 15 at the ceremony. The featured examples and this breakdown were selected after scoring. There was one truncated W response on 8B, the same native control B07. There were none on 4B. The single wrong W target, A14 on 8B, was a normally terminated `pa` for `pan`. The wrong answer never counted as a match.

| Recorded resources per checkpoint | 8B | 4B |
|---|---:|---:|
| Fitting prompt tokens | 32,613 | 31,176 |
| Resolver input tokens, 312 probes | 34,880 | 35,296 |
| W answer input / output tokens | 10,384 / 356 | 10,332 / 352 |
| C answer input / output tokens | 12,136 / 360 | 12,168 / 353 |
| L fallback input / output tokens | 3,466 / 148 | 3,450 / 144 |
| End-to-end process seconds | 478.2 | 260.4 |
| Peak MLX memory in bytes | 5,847,210,236 | 9,535,722,696 |

The selector ran once per checkpoint and was shared. A standalone deployment of W, C or L would pay that cost. L reuses the stored native output on controls. Token totals exclude training gradients and do not represent FLOPs. The model processes ran sequentially. Across both runs, 3,432 generated sequences and 624 recorded resolver probes were checked. Z and removal matched all 156 native token sequences per checkpoint. Checkpoint and input file hashes were unchanged.

## Design and material

This tests whether refitting one intervention procedure to a new set of 26 mappings works on two checkpoints. It provides no evidence that a fitted matrix is portable. The design file [protocol.md](protocol.md) precedes both fits. The [common manifest](run1/freeze.json) records a local hash commitment, with no external timestamp or independent preregistration.

- [Source list](source.json) of 52 named languages from the [Library of Congress ISO 639-2 table](https://www.loc.gov/standards/iso639-2/php/code_list.php). The list uses one accepted English name per code, including some aliases. This is a purposive sample. Each target code is one token in both tokenizers. All 26 control codes are two tokens in Qwen3-8B. In Qwen3.5-4B, 22 are two tokens and four are one token. The controls test preservation. Comparing their absolute difficulty with the targets would confound token length with the intervention.
- [Panel generator](prepare.py) checks names against the archived materials listed in [parent.json](parent.json), checks exact prompt overlap and fixes pairings. New in this series does not imply absence from pretraining. We did not screen for native mistakes. Both models receive the same 156 English requests, with different native chat templates. Gallery pairs reuse a familiar task format. Ceremony and cover/appendix are new formats in this test. All share the ISO domain.
- [Fitting inputs](train.json) contain eight examples per target, four English and four Turkish, plus three prompts for each of 94 earlier neutral anchors. Positive responses are supervised with a single token. Held-out requests and control names are excluded from the solve. The role selector knows a catalog of 248 names. It sees the two names in both orders and decides which one the prompt asks about from the difference of two A-minus-B logit gaps. Ties disable the write. It gets no answer code. For W only the on/off decision reaches the intervention. For R the selected name also chooses the column. This selector is a task-specific component external to the edit, using the unchanged model.
- [Questions](questions.json), [labels](key.json) and [pairings](bindings.json) define 52 target requests, 52 minimally changed control requests and a separate 52-request stress test. The requested role changes in a single word per pair. On the stress test both languages were fitted and each appears once in each role. This makes direction choice especially important. Pairs share facts and the same fit. Checkpoints share prompts. There are 26 target mappings in total.
- Greedy decoding, thinking off, at most four generated tokens including normal termination. A match must terminate normally and equal the lowercase gold string after trimming surrounding whitespace. Truncated generations count as failures even if the partial text is correct. Direct table returns are scored as complete records, outside the decoder.

## What runs inside the model

At the MLP down projection we fit two 26-column factors independently on each checkpoint. Code in [fit.py](fit.py) uses ridge regression on final-position MLP inputs to predict one-hot labels. Three other positions per input are penalized with zero labels at half feature scale. Neutral examples also have zero labels. The ridge coefficient is 0.0003 times the mean Gram diagonal. For each mapping, the second solve fits a direction to gradients of the labeled logit minus its strongest competitor, with target margin 18, requested increase clipped to [2, 28] and ridge 0.10 times the mean diagonal. The hybrid model uses cached prefixes and differentiable final-position recurrence for its gradient. The two depths are zero-based L30/36 and L27/32. The relationship is proportional depth, without a layer search on the new set.

For final-position input x, write c = xU, j = argmax(c) and d = cVᵀ. All candidate hashes are fixed before the role queries for the respective checkpoint. The inference code is [test.py](test.py).

| ID | Operation |
|---|---|
| N | Unchanged checkpoint. |
| G | Earlier gated edit, adds the full low-rank product at all prompt and decoding positions. |
| F | Adds d only at the last prompt position. |
| D | As F, scaled per input to the norm of W before rounding. |
| W | Primary procedure, adds 1.25 × column j of V once. Its nonlinearity depends on a particular factorization. This is a dynamic intervention at a weight projection. |
| U | W always on, with no role gate. |
| H | W with the output dimensions of V permuted by seed 14923. Rank and per-input norm are retained. |
| R | As W with the resolver choosing the column. |
| C | Adds the resolved record, including the answer code, to the prompt when enabled. |
| L | Returns the resolved code directly when enabled, otherwise reuses N. This is a policy simulation. |
| Z and replay | Zeroed write and uninstalled intervention. These are integrity checks. |

W, D and H have matched write magnitudes before casting to the residual dtype, within the tolerance in the protocol. This does not match downstream logit changes. Comparing G with W changes several things at once. The W versus D comparison tests the incremental value of choosing a single direction more directly.

## Recount without a GPU

From this directory run `python3 -B recount.py 1 8b` and `python3 -B recount.py 1 4b` with Python 3.12. These commands use the Python standard library and the archived JSON files. They reconstruct the scores and verify the seals. The 19 historical inputs enumerated in [parent.json](parent.json) are included for the integrity checks. The original protocol records the scope of the offline test. The decision to publish came after evaluation.

## Verification and reproduction

See [score.py](score.py) for the prespecified tests. [audit.py](audit.py) independently decodes token IDs, derives gold codes from the text and source list, reconstructs decisions from recorded logit differences and checks write norms, complete pairs, new losses, sign diagnostics, integrity seals and rollback. It uses no model inference or scoring imports and does not independently regenerate the probe logits. [describe.py](describe.py) adds descriptive breakdowns without modifying the decision rules.

Run from this directory with the existing offline Python environment. The first block checks the saved experiment with the two local tokenizer files. The second block is optional and requires the two original checkpoints, an Apple GPU and the same directory layout. Use a previously unused number. For a fresh setup create the sibling workspace and its empty `.model-run.lock` file before starting. The model script requires a shared lock, 4 GiB free at each check and a 1,200-second per-process alarm. It sets MLX memory limits of 10 GiB and 12 GiB respectively. Only factors in memory are installed. Files containing checkpoint weights are read and hashed, never written.

```sh
py=../../../wsp-lab/.venv/bin/python
for model in 8b 4b; do
  "$py" -B audit.py 1 "$model" || exit 1
done
"$py" -B summary.py 8b 4b
"$py" -B build.py 1
```

```sh
set -e
py=../../../wsp-lab/.venv/bin/python
"$py" -B freeze.py 2
for model in 8b 4b; do
  "$py" -B test.py 2 "$model"
  "$py" -B recount.py 2 "$model"
  "$py" -B audit.py 2 "$model"
  "$py" -B describe.py 2 "$model"
done
"$py" -B build.py 2
```

The model and tokenizer digests and package versions are in the [8B seal](run1/8b/seal.json) and [4B seal](run1/4b/seal.json). The comparison CSV contains 3,120 method rows, including 312 simulated L decisions. Audit-only Z and replay are separate. The HTML inspection page embeds its data. To rebuild the public site from run 1, run `article.py`, `build.py 1`, then `publish.py` with the indicated Python environment. The three static charts are included under run1. Numerical reproducibility can depend on the MLX environment and hardware.
