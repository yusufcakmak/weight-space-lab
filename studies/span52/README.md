# Span52 · Can a second intervention finish the answer?

**Qwen3-8B completed 41 of 52 two-token language codes after one intervention and 52 of 52 after a second.** Both conditions used the same fitted directions. The second intervention applied the same vector with the opposite sign when the model read its first generated token.

The broader task has a shortcut. A dictionary using the same routing decisions scores **104/104** on targets. Span52 scores **99/104**. The experiment measures control of generation in a known catalog. It leaves open whether a model edit can do anything useful beyond that catalog.

[Recount the results](#recount-the-results) · [Inspect an answer](evidence/span52.json) · [Earlier experiments](#how-we-got-here) · [Next test](#what-would-change-the-conclusion)

## Watch the second token

> The introduction was written in Galician and the conclusion in Sindhi. Give the lowercase three-letter ISO 639-2 language code for the introduction only.

| Condition | Generated text | Token IDs | Outcome |
|---|---|---|---|
| Native and first pulse only | `gl\n\nThe introduction` | 6072, 271, 785, 16800 | Cut off |
| Two pulses | `glg` | 6072, 70, 151645 | Exact, normal stop |

Search for `0b6ffd8b1696` in the [answer file](evidence/span52.json). Both paths chose the same first token. Across the panel the second pulse recovered 11 answers spanning eight language codes. The comparison isolates the benefit of the second pulse given training for that schedule. An equally trained positive second pulse remains untested.

## Results on the same 156 requests

| Policy | One token /52 | Two tokens /52 | Targets /104 | Controls /52 | Previously correct lost | Wrong code matches |
|---|---:|---:|---:|---:|---:|---:|
| Native | 13 | 22 | 35 | 22 | 0 | 1 |
| Earlier 26-direction policy | 49 | 22 | 71 | 22 | 0 | 0 |
| 52 directions, first pulse only | 47 | 41 | 88 | 22 | 0 | 0 |
| **Span52** | **47** | **52** | **99** | **22** | **0** | **0** |
| Span52 with Sentry | 46 | 51 | 97 | 22 | 0 | 0 |
| Rotated directions | 14 | 20 | 34 | 22 | 3 | 3 |
| Forced intervention on controls | 47 | 52 | 99 | 18 | 5 | 8 |

The primary rule required at least 95 target answers, zero losses and zero wrong matches. Span52 passed on this panel. It corrected 64 errors across 43 codes, preserved 57 previously correct answers and changed three errors into other errors. Both questions were correct for 47 of 52 codes. The five misses were `ile`, `lam`, `pan`, `sun` and `ven`. The earlier policy scored two more correct answers on the one-token group.

**What did the controls protect?** The router declined all 52 control edits. Every token sequence stayed identical, including 30 wrong responses. Forcing the trained distractor on those prompts broke five correct responses and fixed one. This measures the value of abstaining on recognized controls. It gives no assurance for an unknown request. Sentry vetoed four actions on the primary arm, blocking two repairs and preventing no loss. Its prevention rate is undefined because there were no losses to catch.

**Dictionary check, added after the run.** Each of the 156 archived selections matched the intended slot or abstention. We mapped selected slots to the reference codes used during fitting. A zero selection kept the native response. This gave 104/104 targets and 22/52 controls without generating the target codes. The [recount](recount.py) computes it from the recorded routes and training catalog, with test labels used only for scoring. It is a reference baseline for this closed task.

## Protocol

- **Data.** [ISO 639-2 codes](https://www.loc.gov/standards/iso639-2/php/code_list.php), English synthetic prompts, two templates. Each of 52 target names appears as the requested language twice with different partners. Each pair supplies two questions with the role swapped. Controls request 52 other languages, each paired with a trained distractor. The control codes are disjoint. The templates are shared. Answers are correlated and token length is confounded with language identity.
- **Method.** Qwen3-8B, MLX 4-bit, thinking disabled. An external scorer uses role-word overlap and order, with a supplied name catalog. A temporary vector at the output of layer 30's MLP changes the last prompt position. The 26 original directions use individual columns of the [earlier fit](../../experiments/lexicon-column-audit/). The other 26 use four single-name training prompts each. Their fitting objective uses the reference first token to train the second. Both groups use norm 60. The two-token schedule applies the negative direction at the next position. The known slot determines the schedule. No reference token is supplied during test generation. No persistent weight change is measured.
- **Controls.** The previous 26-direction policy uses a different mixture and strength. First pulse only removes the second pulse at inference. Rotation moves each selected slot by 13 within its length group. Forced routing applies the sole trained direction on controls. Sentry is a secondary forecast using two rivals per generated step, a 0.25 predicted margin threshold and reverse-name checks.
- **Scoring.** Greedy output, four tokens including the stop. Exact case-sensitive match after trimming, with final token 151645. Losses count native correct answers becoming wrong. Wrong matches count responses containing a standalone wrong catalog or partner code, even in truncated text, ignoring case. Matching text alone cannot establish copying. Both safety columns cover all 156 requests.
- **Integrity.** The local runner sealed the plan before fitting, direction hashes before evaluation, forecasts before nonzero test interventions and outputs before scoring. Zero offset and native replay matched, and the checkpoint hash was unchanged. Local hashes cannot independently establish timing. Model artifacts and the private runner are excluded. This release supports independent rescoring of exported answers.

## How we got here

[Router](evidence/router.json) moved from 41 to 73 exact answers out of 104 on its own panel. A simple word-overlap selector tied it. Sentry reduced the count to 72. [Band](evidence/band.json) used a new panel. A globally calibrated 2× strength scored 82/104. Per-direction calibration scored 73, falling to 67 with Sentry. Six repairs were blocked. The 26 excluded requests limited even perfect routing within that policy to 88/104. These panels differ, so their scores do not form a learning curve.

### Earlier warning tests

For each direction we compared a fixed mixture with a boosted mixture on the 102 prompts outside that direction's two targets. Each row except Sindhi reuses 104 questions across 26 boosts. Sindhi locks direction 19 alone. A false alert is a warning without a loss. Retention simulates keeping the fixed answer on warnings. The first two studies measured predictions. This common retrospective count uses Triage's combined rule, Sentry's path rule and the later guard decisions. It does not replace the original study criteria.

| Evidence | Losses flagged | False alerts | Repairs retained |
|---|---:|---:|---:|
| [Triage](evidence/triage.json) | 37/42 | 223 | 17/17 |
| [Sentry](evidence/sentry.json) | 42/42 | 173 | 4/16 |
| [Guard](evidence/sentryguard.json) | 48/48 | 122 | 25/40 |
| [Confirm](evidence/sentryconfirm.json) | 16/17 | 38 | 5/5 |
| [Repeat](evidence/sentryrepeat.json) | 18/18 | 77 | 16/16 |
| [Transfer](evidence/sentrytransfer.json) | 24/24 | 97 | 20/27 |
| [Sindhi](evidence/sindhi.json) | 2/3 | 5 | 2/2 |

## Recount the results

From the repository root with Python 3.10 or later, run

```sh
python3 studies/span52/recount.py
```

The script checks [SHA-256 digests](evidence/SHA256SUMS), reads the exported prompts, references and responses and recomputes the tables without model access. Each answer is an array of decoded text and generated token IDs. Use the question ID to join `questions`, `labels` and policy outputs. In the earlier files, `trials` contains each boost and its warning list. The script uses the stored text and checks the stop token. It does not regenerate logits or refit directions.

## What would change the conclusion?

For the next evaluation, hold out relation wording and ask for a derived answer requiring two facts. Compare with both direct lookup and lookup plus the same composition rule. Test a saved, reloaded low-rank weight update without a runtime name router. Include new near and distant controls with enough originally correct answers to measure harm. Keep initial errors and abstentions visible. Measure Sentry on a separate, deliberately challenging panel with real regressions and count useful repairs it blocks. These are proposed tests, with no results yet.
