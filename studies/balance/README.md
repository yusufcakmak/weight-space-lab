# Can an intervention screen preserve the fixes it would have blocked?

**Balance-001 · 16 December 2026 · Both checkpoints passed the two 90% thresholds.** In a prospective screen on 104 fresh English questions, the individual rule flagged 61 of 62 off-target regressions before the model ran the candidate changes. Keeping the fixed answer only on protected requests would have retained all 117 observed repairs. A much simpler sign rule tied both totals. The ablation supports the value of considering the direction of a change. This study cannot establish that the learned probabilities are necessary.

[Explore individual decisions](https://yusufcakmak.github.io/weight-space-lab/balance/) · [Records](../../docs/balance/records.json) · [Recount](recount.py)

![The 179 observed changes in correctness. Each square is one comparison.](../../docs/balance/outcomes.png)

| Model | Losses caught | Repairs kept | Remaining losses | Warnings without a loss | Unrestricted → replay net |
|---|---:|---:|---:|---:|---:|
| Qwen3-8B | 12/12 (100%) | 57/57 (100%) | 0 | 404/416 | +45 → +57 |
| Qwen3.5-4B | 49/50 (98%) | 60/60 (100%) | 1 | 367/416 | +10 → +59 |

Each row contains 2,600 off-target comparisons, including repeated questions. Net counts assign equal value to one repair and one regression, relative to the fixed sum. Only 2.9% and 11.8% of protected answers respectively would have suffered a regression. Most warnings involved no change in correctness. This approach can be costly if every alert requires human attention.

## What the controls tell us

| Policy on this same panel | 8B caught | 8B kept | 4B caught | 4B kept |
|---|---:|---:|---:|---:|
| Earlier top-two group rule | 12/12 | 40/57 | 33/50 | 37/60 |
| Individual predicted loss only | 12/12 | 0/57 | 49/50 | 32/60 |
| Individual sign and margin | 12/12 | 57/57 | 49/50 | 60/60 |
| Individual loss minus repair | 12/12 | 57/57 | 49/50 | 60/60 |

![Four rules compared with an equal budget. Sign and the two-stage rule tied on both endpoints.](../../docs/balance/rules.png)

Every rule in this table protected exactly 416 answers per checkpoint. The individual loss-only control blocked 85 repairs despite matching the number of detected regressions. Both individual rules that considered direction avoided that cost. The earlier group rule also differs in its unit of action and score. Only the individual comparisons hold the unit fixed.

The trained rule and sign control made different decisions on 152 comparisons on 8B and 122 on 4B. They differed on only two changes in correctness, both losses on 4B under reversal of the Filipino direction. The trained rule caught D08 (North Ndebele) and missed B21 (Sundanese). The sign control did the opposite.

**The one missed loss.** An office had a brochure in Panjabi and a questionnaire in Sundanese. The question requested the questionnaire code. The fixed answer `sun` changed to ` sund`. The model assigned 2.43% loss probability and 1.32% repair probability. Its positive net risk ranked 19th for this reversal, below the 16-answer cutoff. We kept the cutoff unchanged.

![Of 832 warnings, 61 flagged an actual loss.](../../docs/balance/alerts.png)

## Probability quality and concentration

| Checkpoint and event | Brier loss ↓ | Historical frequency baseline ↓ | Sum of probabilities | Observed |
|---|---:|---:|---:|---:|
| 8B loss | 0.00214 | 0.00459 | 11.79 | 12 |
| 8B repair | 0.01241 | 0.02163 | 46.27 | 57 |
| 4B loss | 0.01246 | 0.01901 | 43.55 | 50 |
| 4B repair | 0.01072 | 0.02274 | 44.37 | 60 |

Both estimates beat historical frequency on squared probability error in both models. The summed repair estimates fell short by about 11 and 16 events. A successful ranking does not imply well-calibrated absolute probabilities.

The 8B losses came from four distinct questions and the repairs from 13. The 4B losses came from 11 questions and the repairs from only five. Two 4B questions account for half of its losses. Giving each affected prompt equal weight yields loss recall of 100% on 8B and 90.9% on 4B. Removing any one requested language from scoring leaves 4B event recall between 96.8% and 100% with rankings held fixed. These are descriptive checks. The observations are correlated.

## What lies outside the headline

* Both requests were correct in 9/52 native and 24/52 fixed scenes on 8B, and 22/52 native and 37/52 fixed scenes on 4B. Under the 24 changes to neither named language per scene, joint correctness moved from 611 to 620 of 1,248 in the 8B replay and from 914 to 946 in the 4B replay.
* When the intervention targeted the other named language, 8B caught one loss and kept four repairs. On 4B it caught three losses and kept one repair. Most events came from changes to directions absent from the prompt.
* Directly reversing the requested language's own direction caused 28 losses on 8B and 43 on 4B, with zero direct repairs. The policy excludes these cases by design. The experiment tests collateral changes under a stress intervention. It does not show that the intervention fixes its intended target.

The next useful test should hold the sign control and learned rule fixed and collect enough diverse cases where the rules disagree to distinguish them. The ranker uses the requested identity and supervised directions. Transfer to other tasks and independently collected requests is open.

## The decision rule

The earlier Duet experiment grouped four questions about a language together. Protecting every answer in a flagged group blocked 41 of 54 repairs on Qwen3.5-4B. In this experiment each answer gets an individual decision before we measure the candidate reversal. At most 16 of 100 off-target answers are protected per reversal. This matches the old maximum of 416 answers across 26 reversals, with a different unit of action.

There are three mutually exclusive outcomes. A correct answer can become wrong or incomplete, an incorrect answer can become correct, or correctness can stay the same. The third category includes changes from one error to another. We estimate two numbers for each candidate and question.

1. A logistic regression estimates **p**, the probability that correctness changes. It uses the starting first-token gap and the smaller of the two predicted margins against the original two strongest rival tokens. These are first-order forecasts through the remaining model layers. The starting gap is capped at three logits and divided by two. We clip the predicted margin to [−1, 2] and divide by 0.4.
2. Conditional on a change, a second logistic regression estimates **q**, the chance that the change damages a correct answer. Its input is the forecast drop in the original winner's margin against the original runner-up under reversal of the *requested language's own direction*, divided by four. The regression has no intercept. A zero own-direction effect therefore implies equal conditional odds. This is a modeling assumption. We do not run that reversal to compute the feature.

Estimated loss probability is **p × q**. Estimated repair probability is **p × (1 − q)**. The score is their difference, giving equal cost to one lost answer and one blocked repair. The rule keeps the fixed answer on the 16 largest positive scores or fewer if necessary, breaking ties by prompt ID. All other cases take the candidate answer. The decision is simulated from a ranking saved before measuring any reversal. Every branch is measured. No filter was deployed.

### Development and controls

Two older archives, rivals-001 and duet-001, served as development data. An earlier multinomial fit was sensitive to the choice of panel. We selected the two-stage specification after inspecting those archives, so neither is independent validation. Each model has its own 26 fits. For any requested language, the fit excludes every historical row requesting that language. This leaves 5,000 correlated comparisons per fit. The second stage uses only changes in correctness. Both use unit ridge penalties. Language identities are supplied for indexing and the learned directions are supervised. The scorer does not supply new gold answers, candidate completions or historical answer strings to the decision rule.

Individual controls use the same cap. One ranks by predicted loss alone. The other takes positive own-direction sensitivity and orders those answers by the smaller unscaled two-rival margin. For a positive learned direction coefficient, the sign of the net score is determined by that sensitivity. The learned and sign rules thus share an eligibility condition. The ranking among eligible answers can differ. We also retain the previous grouped top-two rule and other reference scores. Brier losses compare squared probability error over 2,600 off-target rows against the corresponding historical fold frequencies. Fewer errors than a constant reference do not establish probability calibration.

### Fresh panel and limits

We fixed [52 scenes](../../docs/balance/records.json), two requests per scene, about office materials and broadcasts. Both candidate languages were fitted, with cyclic offsets seven and nine. Only the requested role changes within a pair. We checked exact overlap with the earlier panels. Language codes, model family and supervised directions recur. These are separate examples of wording and pairing within a known task. Thousands of repeated comparisons do not give thousands of independent facts.

We retained the earlier temporary activation intervention. The fixed reference adds the sum of 26 directions scaled to 1.25 times the median direction length, at the final prompt position after the MLP in zero-based layer 30 on Qwen3-8B MLX 4-bit and layer 27 on Qwen3.5-4B BF16. One coefficient changes from +1 to −1.5 at fixed scale. Each of 104 questions is measured under all 26 reversals. We exclude the 104 direct reversals of the requested language per checkpoint from the primary analysis. Greedy answers require the exact lowercase ISO 639-2 code after trimming and a normal stop within four tokens including EOS. Thinking is disabled. Both model files must match their original hashes after removal.

The locally sealed pass rule requires **each checkpoint** to catch at least 90% of losses and to retain at least 90% of repairs, with at least five of each. It does not require superiority to every control. The results measure a replay with access to a fixed alternative. They do not establish general-purpose editing or performance on unseen facts.

## Audit the published counts

From the repository root, use Python 3.10 or later.

```sh
python3 -B studies/balance/recount.py
```

The standard-library script checks the [data digest](manifest.json), panel coverage, EOS and token limits. It compares decoded answers with the expected code and reconstructs individual rankings and outcomes. It uses archived group assignments for the grouped control. Brier values are listed as [model, historical frequency]. The missed row records the direction ID, question ID, before and after strings and rank.

In [records.json](../../docs/balance/records.json), the numeric suffix of a question is the requested language ID in `names`. The outer key in `flips` identifies the reversed direction. The four letters A–D distinguish requests. Each model includes native and fixed answers, candidate answers, token IDs, stop flags, forecast margins (`single` and `second`), off-target probabilities and decisions. The sign rule ranks eligible rows by increasing minimum forecast margin. Direct rows are scored separately.

The local study used SHA-256 commitments to the protocol and decisions before measuring outcomes. The manifest records those identifiers. There is no external timestamp or independent preregistration. Local checks included decoding token IDs, comparing optimized and full forward passes on the fixed arm and first reversal, and checking native outputs and file hashes after removal.

This release supports independent outcome recounting. It relies on the exported decoding, features, probabilities and assignments. It does not independently reproduce the model runs, gradient estimates or fitting. The underlying framework and development archives remain private.
