# Research archive

[Research notes and BibTeX](https://yusufcakmak.github.io/weight-space-lab/research/) · [Replication guide](https://yusufcakmak.github.io/weight-space-lab/replicate/) · [Yusuf Çakmak](https://yusufcakmak.github.io/weight-space-lab/author/)

[Lab overview](../README.md) · [Study index](#experiment-index) · [Rebuild the site](#reproduce-the-numbers)

## Recent studies

[View benchmark registrations](../registrations/) for the planned evaluation pool and calibration rules. The studies below report completed measurements.

| Study | Question |
|---|---|
| [Null controls](null-controls/) | How much of a RippleEdits score can a rule earn without reading the question? |
| [Protected write](protected-write/) | Does a fixed layer update keep its effect on other phrasings of the same twelve facts? |
| [Calibration](calibration/) | Does our harness reproduce ROME’s published CounterFact results? |
| [PageSwap](pageswap/) | Does a published page-swap adapter beat a prompt on its own task? |
| [Span52, Band and Router](span52/) | Can a second intervention complete a code, and can a dictionary match it? |
| [Triage through Sindhi](span52/#earlier-warning-tests) | How many useful repairs did the warnings block? |
| [Selective repair · Lift](../docs/field-guide/) | Can strengthening one direction repair two answers without changing the other 102? |
| [Direction controls](direction-controls/) | When two mixtures differ, does keeping a language’s column help generate its code? |
| [Reserve](reserve/) | Can protected weight edits keep their repairs across two model families? |
| [Balance](balance/) | What does a warning cost in missed repairs? |
| [Scope audit](scope-audit/) | Which controls explain the apparent protection? |
| [Read vs. repair](read-vs-repair/) | Can we edit a label that we can identify? |
| [Tag transfer](tag-transfer/) | What transfers when the labels change? |

## How much of an editing benchmark can a rule pass without reading the question?

**[Null controls-001 · ROME on RippleEdits, GPT-2 XL](null-controls/)**

A rule that repeats the edited object for every question averages 58.8 points on RippleEdits `recent`. ROME averages 63.0. On Logical Generalization, Compositionality I and Relation Specificity together, ROME is 22.3 points ahead, with an adjusted interval of 18.0 to 26.8. All three verdicts match what we registered.

The run behind these numbers failed to reproduce the published ROME rows: the popular split was 10.51 points from the paper’s mean, against a limit of 10. It was the second registered attempt, and the first also failed. [Read the result](https://yusufcakmak.github.io/weight-space-lab/null-controls/) · [Methods and limits](null-controls/) · [CPU recount](null-controls/recount.py)

## Does our harness reproduce a published editing result?

**[Calibration-001 · ROME Table 4 on GPT-2 XL](calibration/)**

Before making editing claims of our own, we required our CPU pipeline to reproduce both GPT-2 XL rows of ROME’s CounterFact table. The tolerances were fixed before each run. The unedited model was within 0.95 points of the paper on all six metrics across 7,419 records. For 400 seeded ROME edits, every 90% interval of (ours − paper) fell inside its margin.

| | ES | PS | NS | S |
|---|---:|---:|---:|---:|
| Unedited, ours / paper | 22.12 / 22.2 | 24.65 / 24.7 | 78.21 / 78.1 | 30.44 / 30.5 |
| ROME, ours / paper | 99.75 / 100.0 | 95.50 / 96.4 | 75.30 / 75.4 | 88.82 / 89.2 |

Every edit was rolled back and checked by hash. Twenty pre-edit checks matched the unedited run exactly. The final verifier stopped on a key-order bug in our own code. A corrected verifier, written and tested before we read the results, checks the edit order recorded during the run. [Read the result](https://yusufcakmak.github.io/weight-space-lab/calibration/) · [Protocol and deviation](calibration/) · [CPU recount](calibration/recount.py)

## Does a published weight permutation beat a prompt?

**[PageSwap-001 · Two published page-swap adapters on Qwen3-8B](pageswap/)**

We froze five criteria before inference. Both adapters beat five matched random adapters, then lost to a three-shot prompt on every target panel. Each broke five of 57 correct Span52 controls.

| Held-out items | Random adapters | Adapter | Three-shot prompt | Rule program |
|---|---:|---:|---:|---:|
| SQL /48 | 0 | 30 | 38 | 48 |
| Math /62 | 0 | 36 | 51 | 62 |

A separate A-A run with identical batches reproduced native on all 420 rows after restoring either adapter. The method under test is [PTE-TUNING](https://github.com/alesha-pro/weird-silicon/tree/063d4e43b0018a066648b13bc0c42a55a02f220c/02-pte-tuning) by alesha-pro. [Read the result](https://yusufcakmak.github.io/weight-space-lab/pageswap/) · [Methods and limits](pageswap/) · [CPU recount](pageswap/recount.py)

## Can a weight edit fix the right answer and leave the rest alone?

**[Reserve-001 · Paired weight edits in two model families](reserve/)**

Qwen3.5-4B went from **20/24 to 24/24** on two wordings of 12 locations. The four repairs concerned just two locations. No previously correct answer was lost across 228 initially correct other-zone comparisons. Five wrong answers changed to different errors. A simpler projection matched the target score and copied the edit code one fewer time.

| Checkpoint | Native | Raw edit | Full method | Other losses, raw → full | New copies, raw → full |
|---|---:|---:|---:|---:|---:|
| Qwen3.5-4B | 20/24 | 24/24 | 24/24 | 3 → 0 | 17 → 4 |
| SmolLM2-360M | 0/24 | 12/24 | 0/24 | 7 → 0 | 53 → 0 |

**SmolLM2 lost all 12 raw repairs.** Only Qwen met the pilot criteria. Each arm repeats 24 control prompts across 12 edits. [Review all five arms](reserve/) · [Recount from the exported responses](reserve/recount.py)

## Which repairs survive a warning?

**Balance-001 · Two Qwen checkpoints · Temporary activation changes**

A rule based on predicted harm alone would have blocked **85 of 117 repairs**. Subtracting predicted repair probability preserved **117/117** in replay. Both rules flagged **61/62** off-target regressions. A simpler sign rule tied the best totals and missed a different answer.

[Explore the answers](https://yusufcakmak.github.io/weight-space-lab/balance/) · [Methods and independent recount](balance/) · [Download the records](../docs/balance/records.json)

![Four rules on the same budget. Whole group caught 45 losses and retained 77 repairs. Loss alone caught 61 and retained 32. The two remaining rules caught 61 and retained 117.](../docs/balance/rules.png)

**Only 61 of 832 warnings identified a loss.** We reused 104 synthetic English questions across 5,200 off-target comparisons. Direct reversals caused 71 losses and zero repairs across both checkpoints. We measured collateral effects on known language codes, with no permanent weight changes.

## Ten repairs. What protected the other answers?

**16 December 2026 · Scope audit** · We asked Qwen3.5-4B about each side of 26 new language pairs. Both interventions got all 26 targets right. Forcing the edit on broke **14 of 17** previously correct controls. An external language selector preserved all 17, along with nine existing mistakes.

| Correct answers | Native | With selector | Always on |
|---|---:|---:|---:|
| Fitted language | 16/26 | 26/26 | 26/26 |
| Other language | 17/26 | 17/26 | 3/26 |
| Both answers in a pair | 13/26 | 17/26 | 3/26 |

**A lookup table with the same selector tied the edit at 43/52.** These were synthetic English questions about known mappings. In a separate wording check, replacing “ISO 639-2” with “ISO 639 Part 2” made the selector skip all 52 questions. A perfect target score alone is weak evidence for selective editing.

[Inspect the paired answers](https://yusufcakmak.github.io/weight-space-lab/scope-audit/) · [Methods and limitations](scope-audit/) · [936 answers](scope-audit/answers.json) · [CPU recount](scope-audit/recount.py) · [Earlier 8B tag study and failed transfer](tag-transfer/) · [Medium](https://medium.com/@yusufcakmak/we-fixed-12-answers-in-qwen-without-breaking-a-single-correct-one-then-we-tested-it-again-2a83881a76f9)

## We could read all 52 targets. Which answers did we lose?

**Studies 22–24** · Both Qwen models identified the trained code behind every direction using only unrelated questions. A simpler output-layer check tied that result. The fixed intervention improved complete answers from **68 to 87** on 8B and **69 to 81** on 4B, out of 104. It also broke **two** and **seven** previously correct answers, respectively.

[Read on Medium](https://medium.com/@yusufcakmak/we-could-read-all-52-targets-we-still-couldnt-edit-them-safely-935b937b4c5b) · [Illustrated article on GitHub](read-vs-repair/ARTICLE.md) · [Compare both models](read-vs-repair/) · [Reproduce the counts without a GPU](read-vs-repair/recount.py) · [Inspect the controls](../experiments/lexicon-model-check/cross/answers.csv)

[![On Qwen3.5-4B the 52 trained codes were identifiable. Seven previously correct target answers changed to errors.](read-vs-repair/readout.png)](read-vs-repair/)

On a separate control set, **37/52 stayed 37/52** on 4B. Six answers improved and six regressed. Both checkpoints passed the label test. Only 8B met the full context criterion. The experiment used supervised, reversible interventions during inference and left the stored checkpoints unchanged.

## Both edits scored 52/52. One broke 31 previously correct answers.

In **Study 17** we fitted 26 ISO language codes separately on two Qwen checkpoints. We changed one word in each prompt to ask for the other language. On **Qwen3.5-4B**, an always-on write lost **31 of 40** native-correct controls. Checking which language was requested first preserved all 40. Both versions scored 52/52 on the target questions.

[Medium](https://medium.com/@yusufcakmak/why-52-52-was-the-wrong-place-to-stop-41fc39d458de) · [X Article](https://x.com/yukocan/status/2132755781132882069) · [Explore every answer](https://yusufcakmak.github.io/weight-space-lab/study-17/) · [Read the article](https://yusufcakmak.github.io/weight-space-lab/study-17/article.html) · [Methods and checks](../experiments/lexicon-replication/) · [Download the CSV](https://yusufcakmak.github.io/weight-space-lab/study-17/comparison.csv)

[![A 52/52 target score in both conditions hid a control drop from 40/52 to 9/52.](../docs/study-17/figure-matrix.png)](https://yusufcakmak.github.io/weight-space-lab/study-17/)

| Checkpoint | Native → gated targets | Native → gated controls | New losses with the write always on | Rollback |
|---|---:|---:|---:|---:|
| Qwen3-8B 4-bit | 20 → 51 / 52 | 23 → 23 / 52 | 2 / 23 | 156 / 156 |
| Qwen3.5-4B BF16 | 33 → 52 / 52 | 40 → 40 / 52 | 31 / 40 | 156 / 156 |

Both passed the prespecified accuracy and preservation thresholds. The external selector switched off for every control and preserved existing errors too. A full mixture at matched magnitude tied the single-direction method. Direct lookup reached 52/52 on both checkpoints. The mappings were supervised, the questions were in English and every target code fit one token.

## Atlas Margin passed its protection test with 52.4% less drift

**Can an update improve one decision while limiting how much another moves?** On 64 held-out route prompts, a rank-one update to Qwen3-8B improved departure accuracy from **51 to 56**. Constraining that update reduced the mean absolute shift in the service-type score gap from **3.883 to 1.848 logits** relative to the unconstrained edit.

[Explore the 64 routes](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9#reader) · [Read the full study](../experiments/atlas-margin/README.md) · [Check the frozen criteria](../experiments/atlas-margin/protocol.md) · [Download the data](https://raw.githubusercontent.com/yusufcakmak/weight-space-lab/main/experiments/atlas-margin/run1/comparison.csv)

| What we tested | Result | Evidence |
|---|---|---|
| **Protect the service margin** | **Passed** | Drift fell 52.4% vs the free edit and 68.9% vs its norm-matched version. Both cleared the 25% threshold. |
| **Reverse the edit** | **Passed** | Removing it restored both generated token IDs on all [144 prompts](../experiments/atlas-margin/run1/replay.json). The checkpoint hash stayed unchanged. |
| **Improve answers without regressions** | **Failed** | Seven fixes, two new errors. The unconstrained edit answered 58/64 correctly. Both preserved the same 32 control answers, including eight errors. |
| **Follow a different answer code** | **Failed** | The protected model scored 16/32 after the letters switched, versus 17/32 originally. |

[![Mean absolute service-margin drift was 1.848 logits with protection and 3.883 without it. Corresponding route scores were 56 and 58 of 64.](../docs/atlas-margin.png)](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9)

**See the difference in two trips.** For [Venice to Oslo](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9#T003) and [Madrid to Vienna](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9#T312), the service margin fell by exactly 0.25 logits. The same letter change fixed one departure and broke the other. The original model already identified the service type correctly on all 64 routes. The 52.4% figure measures score stability. It does not imply fewer service errors.

## Why work on an existing checkpoint?

We want to test a change between model releases, specify which neighboring answers must survive and roll back a failed update. Imagine teaching an assistant a new API while checking that examples for the old version still compile. That is a proposed application. The early studies used Qwen checkpoints. Reserve added SmolLM2.

**Can we update one relationship in a language model, control when it uses that update, and leave unrelated answers intact?**

A model can give the right answer to a familiar question for several reasons. It may have learned a relationship, picked up a cue in the wording, or simply become more likely to emit one particular name. Those explanations make different predictions when we reverse the question, change the facts, or give the model an exception.

We use **weight-space programming** to mean fitting small, reversible changes to a frozen model and testing the behavior those changes produce. The aim is to understand where this approach works, where a prompt is enough, and where the intervention causes harm.

Our long-term aim is a framework for specifying, applying, testing and reversing model edits. The experiments below test individual requirements for that framework. We still lack a reliable way to predict collateral changes before running the model.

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

Studies 01–09 use the same frozen **Qwen3-8B, 4-bit MLX** checkpoint. The archive contains **9,396 first-run records** across conditions, including 96 diagnostic validation outputs in study 09. The second runs of Atlas Stop and Atlas Bias add 3,072 replay records, counted separately. Many prompts ask about the same underlying fact. Each study has its own panel and decision rule, so the counts should stay separate.

## Experiment index

| Study | Why we ran it | What happened | Evidence |
|---|---|---|---|
| **24 · [Second-model check](../experiments/lexicon-model-check/)** | Does each result hold on Qwen3.5-4B? | 52/52 label matches. One panel missed the context threshold. Six fixes and six losses left controls at 37/52. | [Two-model comparison](read-vs-repair/) |
| **23 · [Cache crossover](../experiments/lexicon-cache-crossover/)** | Can the original continuation preserve more answers? | One 8B control recovered. No gain in languages with both answers correct. | [Answers](../experiments/lexicon-cache-crossover/run1/answers.csv) |
| **22 · [Column audit](../experiments/lexicon-column-audit/)** | Can we read a direction’s label, and does context matter? | All 52 identified. Both 8B panels passed the context threshold. | [Direction scores](../experiments/lexicon-column-audit/run1/columns.csv) |
| **17 · [Lexicon Replication](https://yusufcakmak.github.io/weight-space-lab/study-17/)** | Can the procedure work on 26 fresh mappings and a second model? | 51/52 and 52/52 with zero new control losses. No advantage over a matched-size alternative. | [3,432 generations](../experiments/lexicon-replication/README.md) |
| **01 · [Zoro](https://yusufcakmak.github.io/weight-space-lab/zoro.html)** | Could a rank-one change to layer 29 repair a recurring mistake across 24 phrasings? | It fixed 20 answers and broke two controls. Ten examples in the prompt scored one target higher. | [Rejected · 672 answers](../experiments/zoro/README.md) |
| **02 · [Meridian I](https://yusufcakmak.github.io/weight-space-lab/?study=1)** | Could the model store ten new assignments and retrieve them in either direction? | A linear output edit scored 42/50 forward and 0/10 in reverse. The full registry in context scored 50/50 and 10/10. | [Rejected · 700 answers](../experiments/meridian/run1/result.json) |
| **03 · [Meridian II](https://yusufcakmak.github.io/weight-space-lab/?study=2)** | Would direct training in both directions solve the reverse task? | Reverse accuracy reached 30/30. Nine previously correct control answers broke, including three geography answers. | [Rejected · 960 answers](../experiments/meridian-v2/run1/result.json) |
| **04 · [Meridian III](https://yusufcakmak.github.io/weight-space-lab/?study=3)** | Could the model learn when to apply the same output update? | The fixed and gated versions gave identical answers on all 80 targets, with 75 correct. New control errors fell from seven to zero. | [Passed this panel · 1,080 answers](../experiments/meridian-v3/run1/result.json) |
| **05 · [Atlas Loop](https://yusufcakmak.github.io/weight-space-lab/?study=4)** | Can a model reverse or combine 24 directed links? | The forward edit scored zero in both tasks. It started 23/24 forward answers correctly but completed only three. | [Diagnostic · 768 answers](../experiments/atlas-loop/run1/result.json) |
| **06 · [Atlas Stop](https://yusufcakmak.github.io/weight-space-lab/?study=5)** | Can changing only the end token score repair incomplete route answers? | The learned vector raised full accuracy from 14/96 to 77/96 with identical first tokens. Control losses against original Qwen remained. | [Stopping criterion only · 1,920 answers](../experiments/atlas-stop/run1/result.json) |
| **07 · [Atlas Bias](https://yusufcakmak.github.io/weight-space-lab/?study=6)** | Does stopping require a learned vector? | On a fresh map a fixed +28 bonus beat the vector on routes, 36/48 to 31/48. Three previously correct controls broke. | [Trade-off · 1,152 answers](../experiments/atlas-bias/run1/result.json) |
| **08 · [Atlas Factorial](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=8)** | Can direction and service edits be added safely? | Accuracy fell from 52/64 to 48/64. Five previously correct near controls broke. | [Rejected · 1,280 records](../experiments/atlas-factorial/README.md) |
| **09 · [Atlas Margin](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9)** | Can constraints on training margins reduce drift on new prompts? | Service drift fell 52.4% vs the free edit. Two correct answers broke. | [Margin only · 864 records](../experiments/atlas-margin/README.md) |

[Earlier pilots](../HISTORY.md) · [Meridian methods and replay](../experiments/README.md) · [Zoro training and replay](../experiments/zoro/README.md)

## Why a right first token can still produce a wrong answer

On a fictional map, Qwen generated [Starbucks when the answer was Star](https://yusufcakmak.github.io/weight-space-lab/?study=6#F01-B). In Atlas Stop a 16 KiB vector fitted on 24 other words repaired **63 of 66** cases that started correctly and continued too far. That conditional rate corresponds to **77/96** complete answers. A shuffled vector repaired one. The separate route matrix was 384 KiB per map.

We tried nine constant bonuses on the recorded score margins, then fixed +28 before running Atlas Bias. On that fresh panel, the bonus fixed five more route questions than the learned vector. It also cut [Apple Road](https://yusufcakmak.github.io/weight-space-lab/?study=6#C01-B), [Washington, D.C.](https://yusufcakmak.github.io/weight-space-lab/?study=6#G02-B) and [Indian Ocean](https://yusufcakmak.github.io/weight-space-lab/?study=6#G19-B) short. The vector preserved all three, yet the combined route and stopping edit still lost 14 controls against the original model. Neither method dominated.

[Atlas methods, checks and limitations](../experiments/atlas-stop/review/README.md) · [Paired answers](../experiments/atlas-stop/review/pairs.csv) · [Research context](https://yusufcakmak.github.io/weight-space-lab/#references)

## A closer look at Meridian III

[![Two matrices of recorded answers. The fixed and gated edits got the same 75 targets right. New control errors fell from seven to zero.](../docs/archive.png)](https://yusufcakmak.github.io/weight-space-lab/?study=3#C02-P)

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

The [raw records](../experiments/meridian-v3/run1/answers.jsonl) also show why accuracy alone is insufficient. After swapping Canada and France, all 16 revised prompts were correct. Of the other 64 target responses, 63 stayed identical. [V10](https://yusufcakmak.github.io/weight-space-lab/?study=3#V10-S) changed from France to Italy. Both were wrong.

## Where the intervention happens

Meridian III adds a 4,096 × 20 rank-18 matrix to the output computation for ten country and ten color tokens. Each position uses the current normalized hidden state h. The gated variant scales the same update by **clip(4 h·w − 2, 0, 1)**. The 4,096-element vector w was fitted using training states, post-answer states, protection examples and 70 additional negatives. Together the FP32 matrix and vector occupy 336 KiB. No prompt string matching or constrained vocabulary is used.

## What remains open

The three Meridian panels each use a new permutation of ten assignments. Study 04 explicitly trained both directions in English and Turkish. Its gate adds a nonlinear operation and uses extra negative examples. The result supports a narrow claim about preserving answers on this panel. It leaves open whether a model can infer an unseen reverse relation, combine two learned facts, or produce a complete answer reliably as the number of records grows.

The first five studies have one archived run each. Atlas Stop and Atlas Bias each have two byte-identical response logs from the same machine. The next test should mix one-token and multi-token destinations on the same map. The protocols and hashes were recorded locally without independent timestamping. A GPT-6.3 Astra planning discussion informed the experimental design. Those early experiments used Qwen alone.

## Reproduce the numbers

From the repository root in a fresh clone with Python 3.12, no ML dependencies are needed to check the logs and rebuild the offline site.

```sh
python3 -B build.py --check
python3 -B build.py
```

Open [docs/index.html](../docs/index.html) in a browser. The Three.js camera projects a schematic of the 36 transformer blocks. Zoro shows measured block RMS from the actual rank-one factors. Meridian and Atlas Loop plot first-step log probability differences. The other Atlas studies compare measured end-token margins up to the point where the token histories diverge. No activations are inferred from the drawings. See [visualization dependencies](../docs/vendor/README.md).

**Independent replications welcome.** Send a held-out panel, a counterexample, or a methodological critique to [Yusuf Çakmak on X](https://x.com/yukocan).
