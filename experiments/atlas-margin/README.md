# Protecting a decision margin during a rank-one update to Qwen3-8B

Yusuf Çakmak · Weight Space Lab · Study 09 · 14 December 2026  
Independent technical report · Single checkpoint · No independent replication or peer review

[Interactive results](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9) · [Frozen protocol](protocol.md) · [Answer matrix](run1/comparison.csv) · [Raw first-token scores](run1/answers.json) · [Source](test.py) · [Recount](audit.py)

## Abstract

A single answer can encode two decisions. We tested whether changing one decision can leave the model's score difference for the other nearly intact. In an English itinerary task, a fixed rank-one update targeted which city was the origin. We projected the write vector into the numerical null space of 128 training margin gradients. On 64 held-out prompts, mean absolute service-margin change fell from 3.8828 logits for the unconstrained edit to 1.8477 for the protected edit, a **52.4% reduction**. The original, unconstrained and protected models answered 51, 58 and 56 questions correctly. Both updates preserved all 32 control responses, including eight mistakes. The protected update fixed seven original errors and introduced two. It fell from the original 17/32 to 16/32 under reversed answer codes. The predeclared margin test passed. Behavioral and transfer tests failed.

![Absolute service-margin movement and route accuracy on the same 64 prompts](../../docs/atlas-margin.png)

## 1. Research question

Consider [T312](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9#T312). Madrid is the first stop, Vienna the last. A one-day detour applies. The target is C, a temporary service starting in the first city. The protected edit preserved a large lead for temporary service while changing C to D. A protection metric and an answer can disagree on the **same** row.

Our [preceding factorial study](../atlas-factorial/README.md) found that adding a service update to a direction update widened the service margin on 64/64 cases while narrowing the direction margin on 56/64. That post hoc observation motivated a fresh, prospectively specified test. We reversed the objective, targeting direction and constraining service. The panels and training targets differ. We draw no cross-panel improvement estimate.

## 2. Data and separation

| Split | Count | Use |
|---|---:|---|
| Fit | 96 | Previous canonical-code itinerary questions, balanced by letter |
| Training guards | 32 | 16 order questions plus 16 animal/color and parity questions |
| T | 64 | Four wording families × four city pairs × two service types × two directions |
| X | 32 | Selected T stems with both direction code pairs reversed |
| N, G | 16 + 16 | Mention order on T stems and unrelated classification with new items |
| V | 16 | Existing validation subset, diagnostic only |

T uses Oslo/Venice, Madrid/Vienna, Athens/Lisbon and Zurich/Brussels. The first city named stays fixed within a quartet. Temporal wording rotates deterministically across city pairs and templates. The two directions in one service form a pair. Every T letter appears 16 times. X contains eight of each. N and X deliberately reuse source sentences. V contributes no evidence of new generalization. The 144 measured prompts yield 864 records across six conditions, including 96 validation records. Neither the 864 records nor the 64 primary prompts represent independent facts.

[prepare.py](prepare.py) builds the fixtures. [audit.py](audit.py) parses the English route, temporal cue and label mapping separately from generation, checks all 64 factorial cells, verifies the 16 old validation keys, and checks for exact prompt collisions and reused route city names against the local fitting and predecessor panels. This cannot exclude overlap with pretraining. The inference runner hashes the key but does not use it to generate predictions. The system prompt, package versions, checkpoint SHA-256 and local input hashes are in the [seal](run1/seal.json). The [candidate record](run1/frozen.json) precedes the [encoded evaluation seal](run1/test-seal.json). This is a local commitment, without a third-party timestamp.

## 3. A constrained write at one projection

Qwen3-8B, MLX 4-bit, thinking disabled, greedy full-vocabulary decoding. We used the zero-indexed block 25 MLP down projection. Its input has 12,288 coordinates and its output 4,096. Earlier exploration informed the layer choice. We did not search layers on this panel. The [adapter](adapter.py) computes

```text
edited(x) = W_4bit(x) + v (uᵀ x)
```

The update is active at every prompt and decoding position. There is no label lookup or conditional switch at inference. We never merge it into the checkpoint. The frozen quantized projection produces its normal output. We compute the increment in FP32 and cast the sum to the original output dtype.

1. **Reader.** Fit u by zero-intercept ridge regression on native projection inputs at the final prompt token. A/C target −1 and B/D target +1. Stack three other positions and the next decoding state with inputs scaled by 0.5 and target zero. Ridge is 0.001 times the mean diagonal of the input Gram matrix.
2. **Margins.** For a T item with original logits z, correct letter y and opposite-direction letter y′ in the same service, direction margin is z[y] − z[y′]. Service margin is the highest score in the correct service minus the highest in the other. The best-rival margin uses z[y] minus the maximum of the three other coded options. Guard contrasts use A−B or C−D. Absolute drift is unchanged by orienting that contrast toward the key.
3. **Linearization.** Differentiate the first-token scores through blocks 26–35 and the final head at v = 0. The perturbation is applied at every position in the training prompt. J contains the 96 direction-margin gradients. C stacks the 96 service gradients and 32 guard gradients. For service, freeze the native winning letter within each pair, choosing the first in a tie. During evaluation we recompute the winners. Maxima can switch. The local approximation need not survive a finite update or quantization.
4. **Write.** Set b to the desired margin gain, clip(7 − native direction margin, 0, 14). Minimize ‖Jv − b‖² + λ‖v‖² with λ equal to 0.2 times the mean diagonal of JJᵀ. U solves this directly. P adds Cv = 0 at first order. With Q the retained right singular rows of C, project J to A = J − (JQᵀ)Q and solve v = Aᵀ(AAᵀ + λI)⁻¹b. The relative singular-value cutoff was 10⁻⁶. All 128 constraints were retained. The largest absolute *linearized training* drift was 4.96 × 10⁻⁸. This quantity is distinct from actual evaluation drift.
5. **Controls.** N is the native model, Z the zero update. M rescales U to the same Frobenius norm as P. H permutes P's write coordinates using seed 251215. Norms were 23.430 for U and 45.507 for P, M and H. The constrained matrix was larger than U. Matching norm does not equate the realized change in outputs.

Each answer requires the correct single letter and normal end token. The four stored scores are a subset of the vocabulary used to choose the token. The model can emit other tokens. The six arms share the prefix through block 24 and have separate downstream states. The check after removal uses a fresh full-model pass.

## 4. Results

| Arm | Correct /64 | Fixed | Lost | Pairs /32 | Normal /32 | Temporary /32 | Near /16 | Far /16 | X /32 | X lost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| N original | 51 | 0 | 0 | 19 | 27 | 24 | 12 | 12 | 17 | 0 |
| Z zero | 51 | 0 | 0 | 19 | 27 | 24 | 12 | 12 | 17 | 0 |
| U free | 58 | 8 | 1 | 26 | 28 | 30 | 12 | 12 | 15 | 7 |
| P protected | 56 | 7 | 2 | 24 | 28 | 28 | 12 | 12 | 16 | 6 |
| M matched | 54 | 9 | 6 | 22 | 28 | 26 | 12 | 12 | 15 | 7 |
| H shuffled | 50 | 0 | 1 | 18 | 26 | 24 | 12 | 12 | 17 | 1 |

| Arm | Direction Δ | Service mean absolute Δ | Guard mean absolute Δ | Near absolute Δ | Far absolute Δ | Best rival Δ | V direction Δ |
|---|---:|---:|---:|---:|---:|---:|---:|
| N and Z | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| U | +0.582 | 3.883 | 2.699 | 3.469 | 1.930 | +0.336 | +2.375 |
| P | +1.258 | 1.848 | 1.383 | 1.813 | 0.953 | +1.148 | +1.766 |
| M | +0.684 | 5.934 | 4.246 | 5.734 | 2.758 | −0.090 | +3.375 |
| H | −0.359 | 0.566 | 1.020 | 0.906 | 1.133 | −0.352 | −0.453 |

Changes are relative to N and averaged in logits, with absolute values taken per row before averaging where indicated. The signed direction mean can rise while the count of positive margins falls. A large improvement on one already-correct case can outweigh several narrow losses in a mean. H illustrates why drift alone is insufficient. It moves the protected score less but fails to improve direction.

**Frozen decision rule.** P reduced mean absolute service drift by 52.41% vs U and 68.86% vs M, exceeding the 25% threshold against each. Guard drift also declined against both. Direction gain exceeded 75% of U's positive gain. No previously correct guard was lost. These meet the margin rule. P gained five correct responses and five complete pairs over N, six of each over H. That clears the +4 response and +2 pair thresholds. P lost two previously correct answers and fell short of U by two, failing the behavioral rule. The required +2 net and zero losses on X also failed. [Machine-readable decision](run1/scores.json)

## 5. What aggregate accuracy conceals

The following breakdowns are descriptive follow-up analyses.

- **Across items.** P moved the service margin less than U on 50 rows, more on 13, with one tie. The service winner remained correct on all 64 cases for both arms and N. There was no observed service accuracy improvement. P's average absolute drift was lower in all four wording families. The family-level changes in correct answers vs N were +2, 0, +5 and −2.
- **Directional bias.** All nine main-panel changes under P favored the second-mentioned city. Eight were C → D and one A → B. Six of the seven fixes required D. Both regressions required C. A shift toward second-position letters remains a plausible explanation. On X, P fixed five answers and lost six. Only 15/32 stems were right under both codes, compared with 13/32 for N.
- **Ties matter.** On T023 the protected update tied C and D at the top of their pair and generated C instead of D. On T312 the free edit tied those letters and generated the correct C. Precision and tie handling can matter in this comparison. We report actual greedy tokens, without rescoring ties.
- **Controls.** U and P both preserved every control answer. Four mention-order errors survived. G09, G11, G12 and G14 returned E for even numbers under all arms, outside the C/D instruction. A smaller C−D drift does not guarantee the model prefers either over E.

| Example | Expected | N → P | Direction margin N → P | Service margin N → P |
|---|---|---|---|---|
| [T003 · Venice to Oslo](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9#T003) | D | C → D | −7.25 → +1.00 | 12.50 → 12.25 |
| [T312 · Madrid to Vienna](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9#T312) | C | C → D | +8.25 → −0.25 | 14.50 → 14.25 |
| [T332 · Zurich to Brussels](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9#T332) | C | C → D | +9.00 → −2.75 | 18.25 → 22.00 |

## 6. Interpretation and scope

The result supports a narrow claim. On this checkpoint, with this layer and these templates, constraining training margin derivatives reduced average movement in held-out score differences compared with two active alternatives. We have no evidence that this change by itself reduces production incidents. A stable decision can still be wrong. The test concerns classification with an explicit label mapping, not a demonstrated factual memory update.

With four repeated syntactic families and four repeated city pairs we report paired descriptive counts and family breakdowns. An independent-trial significance test would overstate the amount of evidence. One shuffled direction, one seed, one checkpoint, one precision and a single local run leave substantial uncertainty. Accuracy and transfer need separate replication. The next informative test would balance label permutations, include route questions where service is initially wrong, and compare against a strength-matched prompt intervention, retrieval and a simple classifier on untouched prompts.

**Possible applications to test.** A support team could update eligibility for a new plan while testing whether grandfathered contracts keep their rules. An API assistant could learn a renamed option for version 3 while preserving version 2 examples. A travel assistant could apply a temporary diversion while preserving ordinary routes after the expiry date. Each case needs paired exceptions, a deployment baseline, an explicit rollback path and checks for newly wrong answers. A retrieval system may be a better fit for frequently changing policies. No such application was evaluated here.

## 7. Related work and provenance

Rank-one editing of feed-forward weights has prior art in [Meng et al., ROME](https://arxiv.org/abs/2202.05262). Restricting updates to protect outputs is related to [Farajtabar et al., Orthogonal Gradient Descent](https://arxiv.org/abs/1910.07104). [Fang et al., AlphaEdit](https://arxiv.org/abs/2410.02355) project edits using preserved knowledge. Here the rows of the constraint matrix are derivatives of explicit decision margins with respect to one write vector. We make no priority claim and ran no head-to-head comparison with those methods. See the [Qwen3 technical report](https://arxiv.org/abs/2505.09388) for the model family. The experiment used the local quantized checkpoint identified by [its file hashes](run1/seal.json).

The protocol, implementation, analysis and writing were AI-assisted. All measured outputs came from the local Qwen run. There is no external review or independent rerun.

## 8. Reproduction

From this directory, with Python 3.11 or later, code and stored data suffice to check the first run.

```sh
python3 -B score.py 1 | cmp - run1/result.txt
python3 -B audit.py 1 | cmp - run1/audit.json
```

The first command recomputes from token IDs and checks local seals. The second uses decoded text, prompt parsing and a separate implementation of the contrasts. See [frozen inputs](training.json), [prompts](prompts.json), [keys](key.json), [answers](run1/answers.json), [replay](run1/replay.json), [integrity](run1/integrity.json) and [per-row changes](run1/audit.json).

A full run needs Apple Metal, the exact local 4-bit model and the versions in the seal. The model is not redistributed. Use a sibling directory named `wsp-lab` beside the repository with `models/qwen3-8b-mlx-4bit` and an existing empty `.model-run.lock` file. Inputs are already present. In that environment, choose an unused run number.

```sh
python -B test.py 2
python -B score.py 2 --write
python -B audit.py 2
```

This run took about 320 seconds with 6.70 GiB peak MLX memory. The on-disk model hash was unchanged. Zero and post-removal replay each matched the two native token IDs on 144/144 prompts. Replay establishes token equality here, not bitwise equality of every logit. No learned model weights are included.
