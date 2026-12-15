# Can the context score predict which answers improve?

[Figure](context-and-repairs.png) · [Source SVG](context-and-repairs.svg) · [Counts](crosscheck.csv) · [Individual codes](by_label.csv) · [New errors](regressions.csv)

**Exploratory analysis of Studies 22–24.** The context score measures how much more omitting the matching direction lowered its own centered token score on matching language questions than on other language questions. It was computed on the original prompts. For each model we split each panel's 26 directions by this score, 13 above and 13 below the median. We then checked the same labels on two separate question templates from the crossover experiment, comparing the fixed vector E with native N. We retained all 52 fitted labels. We excluded controls and historical replay cases. The four panels had no score ties.

| Model and half | Wrong answers repaired | Previously correct answers lost |
|---|---:|---:|
| Qwen3-8B, higher | 11/21 (52.4%) | 1/31 |
| Qwen3-8B, lower | 9/13 (69.2%) | 0/39 |
| Qwen3.5-4B, higher | 9/19 (47.4%) | 5/33 |
| Qwen3.5-4B, lower | 10/17 (58.8%) | 0/35 |

The higher half had a lower observed repair rate on both models. Denominators matter. On 8B the higher half repaired more answers in absolute numbers, but also had more opportunities. As a sensitivity check, we matched pairs of codes within each model and panel on their number of native mistakes. Among pairs differing in repairs, the code with the larger context score repaired more in 11/30 comparisons on 8B and 10/29 on 4B. These pairs share codes.

All six new errors on the separate templates were in the higher half. They came from four codes (Yoruba, Sindhi, Chagatai and Cherokee). On the original templates, six of nine new errors were in that half. This is a hypothesis for a future test, not a validated risk predictor. Scores and outcomes were available before choosing this analysis. The same model family, fitted identities and shared templates limit the evidence. No thresholds, original decisions or model parameters changed.

Run `../../../wsp-lab/.venv/bin/python -B analyze.py` then `../../../wsp-lab/.venv/bin/python -B crosscheck.py` from this directory. The former checks local input digests and the saved raw responses. The latter independently recomputes all counts from the CSV exports. The [source hashes](sources.json) identify the archived inputs. No new model run was performed.
