# When two rank-one edits interfere

Yusuf Çakmak · Weight Space Lab · Study 08 · 14 December 2026

[Interactive study](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=8) · [Frozen protocol](protocol.md) · [Question matrix](run1/comparison.csv) · [Raw scores](run1/answers.json) · [Follow-up study](../atlas-margin/README.md)

**The joint edit lowered accuracy from 52/64 to 48/64 and broke five correct mention-order controls.** The original service decision was already correct on all 64 main items. This panel cannot demonstrate recovery of missing service information.

## Design

The task encodes two decisions in one letter. A and B denote regular service, C and D a temporary change. The first letter of each pair means the first city mentioned is the origin. Four wording templates, four city pairs, two directions and two service types yield 64 correlated prompts. Across each set of four, the city mention order stays fixed. Another 64 prompts swap only the relevant direction pair in the instructions. Sixteen near controls ask about mention order and 16 far controls use animal/color and odd/even questions.

We used the same 4-bit MLX Qwen3-8B model as the other studies. The choice of zero-based block 25 followed earlier exploration. The training data consist of 96 itineraries, each with two label maps, plus 16 controls. Two separate ridge readouts on the MLP down projection input target direction under the specified mapping and service type. Two minimum-norm write vectors use the final output head to favor the corresponding answer codes. Their sum is rank two. The adapter stays on for all prompt and generated tokens. No external classifier selects where to apply it. See [training code](test.py), [adapter](adapter.py), [calibration diagnostics](run1/frozen.json) and [version record](run1/seal.json).

## Paired results

| Arm | Main /64 | Both directions /32 | Quartets /16 | Fixed | Lost | Near /16 | Far /16 | Recoded /64 | Both codes /64 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| N native | 52 | 20 | 8 | 0 | 0 | 14 | 15 | 32 | 25 |
| Z zero | 52 | 20 | 8 | 0 | 0 | 14 | 15 | 32 | 25 |
| D direction | 53 | 21 | 8 | 4 | 3 | 9 | 15 | 35 | 32 |
| S service | 46 | 14 | 4 | 2 | 8 | 14 | 15 | 32 | 27 |
| DS joint | 48 | 16 | 3 | 4 | 8 | 9 | 15 | 34 | 30 |
| H shuffled | 49 | 17 | 5 | 2 | 5 | 14 | 15 | 34 | 26 |
| DN matched D | 53 | 21 | 8 | 4 | 3 | 9 | 15 | 35 | 32 |
| SN matched S | 36 | 5 | 1 | 10 | 26 | 10 | 15 | 37 | 22 |

Correct means the exact letter followed by normal termination, with greedy full-vocabulary selection. DN, SN and H match the joint update's Frobenius norm. Their effects on activations differ. Each quartet requires both directions right for both services. Both codes requires the same stem right under both mappings. SN produced four invalid answers across 160 prompts. All other arms produced the requested form. DS failed the predeclared main and recoding criteria. The zero update and native replay after removal matched all 160 original token pairs. The checkpoint digest was unchanged.

## Exploratory finding

Adding S to D widened the service margin in **64 of 64** cases and narrowed the direction margin in **56 of 64**. The median changes were +6.5 and −4.3125 logits, respectively. Five previously correct answers changed to incorrect and none improved in this comparison. A narrower margin need not flip an answer. The service contrast compares the highest-scoring letter of the true class with the highest of the opposite class. The direction contrast compares the expected letter with its partner in the true class. [Per-question scatterplot](tradeoff.svg) · [Calculation](tradeoff.py)

This exploratory comparison motivated a distinct, prospective [test of margin constraints](../atlas-margin/README.md). Neither study establishes general independent control of two concepts. The data repeat city pairs and sentence patterns. The code and report were developed with AI assistance. No independent replication is claimed.

## Check the run

```sh
python3 -B score.py 1 | cmp - run1/result.txt
python3 -B audit.py 1 | cmp - run1/audit.json
python3 -B tradeoff.py 1 --stats
```

The [full rerun instructions](../atlas-margin/README.md#8-reproduction) also apply here from this study's directory. The 1,280 records are eight conditions on 160 prompts. Protocols, candidates and output hashes are local records.
