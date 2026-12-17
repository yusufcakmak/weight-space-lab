# What is weight-space programming?

An independent technical guide by Yusuf Çakmak. Open the [interactive edition](https://yusufcakmak.github.io/weight-space-lab/field-guide/) for the matrix and the 26 individual boosts. The [PDF](Weight-Space-Programming.pdf) is the static reading copy. The [Markdown](article.md) links to [15 numbered figures and an AI-generated cover](figures/).

[Read on Medium](https://medium.com/@yusufcakmak/what-is-weight-space-programming-c0fc6eed8e7f) · [X discussion](https://x.com/yukocan/status/2133514537093808619)

## Study design

On a fixed Qwen3-8B MLX 4-bit model we tripled one learned coefficient at a time and normalized the mixture. Each temporary intervention was applied to 104 questions with the external gate disabled. Fourteen of the 26 languages had at least one miss under the full mixture. Seven reached two correct answers under their own boosts. Every one of those seven introduced new errors elsewhere. The preselected strict endpoint was **0/14**.

## Recount

Run `python3 -B data/recount.py` from this folder with normal Python settings. It reads the 104 fresh questions, 27 conditions per question and the prior reversal matrix. It checks the main result, off-target losses and downside ranking. It does not run the model, certify the raw logits, verify public studies or reconstruct all historical controls.

- [answers.json](data/answers.json) maps question ID to prompt, expected code and condition map. Each value in that map holds decoded text, stop flag, generated IDs including EOS if present, and the first-token lead over the strongest full-vocabulary rival. The lead is null for partner questions. A and C request fitted languages. B and D request partners. IDs with the same number share a fitted language. The fixed condition applies the full mixture. Each up condition triples one coefficient before rescaling.
- [lift.csv](data/lift.csv) contains one row per separate intervention. The non-target comparison always covers the other 102 questions. [paired-changes.csv](data/paired-changes.csv) lists both own answers even when unchanged, then all other changed token sequences.
- [matrix.csv](data/matrix.csv) holds the historical normalized reversal matrix. Rows are interventions, columns are requested languages. Both axes use the order in lift.csv. Values average four related prompts. Forecasts use the reverse sign of the old delta on other languages. Lowest ID wins ties.
- [forecast-audit.json](data/forecast-audit.json) checks a separate question after the experiment. The top five included the language with the largest mean first-token margin drop in 17 of 26 runs. They covered 18 of 81 off-target correct-to-wrong transitions. Another 34 fell below fifth place and 29 involved partner languages outside the ranking. A question lost in multiple runs counts once per run.
- [panels.csv](data/panels.csv) reports exact totals and normal stops. History here is the regrouped panel. [batch-check.json](data/batch-check.json) reports the original batch layout rerun. The shortest-six omission had no earlier reference.
- [Protocol](data/plan.json) records the local pre-inference commitment. The input, code and vector digests describe private execution artifacts. They are not an independent registration or a model release.

## Linked evidence

[Public archive at the revision consulted](https://github.com/yusufcakmak/weight-space-lab/tree/5d62d3a5df0bf4d1679016a34f3a131a34cb248e) · [Public direction controls](https://github.com/yusufcakmak/weight-space-lab/tree/5d62d3a5df0bf4d1679016a34f3a131a34cb248e/studies/direction-controls) · [Study 17](https://github.com/yusufcakmak/weight-space-lab/tree/5d62d3a5df0bf4d1679016a34f3a131a34cb248e/experiments/lexicon-replication)

All studies in this guide use selected evaluation panels. New wording still asks about fitted mappings. Seven successful language pairs involve seven separate interventions. No single boost achieved selective repair under the specified test.
