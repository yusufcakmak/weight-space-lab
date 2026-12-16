# Reserve-001 · Bounded edits and margin protection

This is a small paired test on two local models. It asks whether adding output-margin constraints and a size limit to an input projection baseline keeps useful corrections while reducing damage. Each targeted update starts from the unmodified model. No external classifier or routing uses answers to select a branch.

## Results

**Qwen3.5-4B passed the local pilot criteria. SmolLM2-360M did not.** The full combination showed no advantage over input projection alone on the main Qwen endpoints. These results do not support a general cross-family claim.

| Model | Edit | Correct targets / 24 | Retained raw repairs | Same-zone losses / 12 checks | Other losses | New copies | Other cuts | Other repairs |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen | Native | 20 | — | — | — | — | 0 | — |
| Qwen | Raw | 24 | 4/4 | 0 | 3 | 17 | 0 | 1 |
| Qwen | Projected | 24 | 4/4 | 0 | 0 | 3 | 0 | 0 |
| Qwen | Projected + cap | 24 | 4/4 | 0 | 0 | 3 | 0 | 0 |
| Qwen | Weak raw | 24 | 4/4 | 0 | 3 | 17 | 0 | 1 |
| Qwen | Full | 24 | 4/4 | 0 | 0 | 4 | 0 | 0 |
| SmolLM2 | Native | 0 | — | — | — | — | 132 | — |
| SmolLM2 | Raw | 12 | 12/12 | 2 | 7 | 53 | 79 | 19 |
| SmolLM2 | Projected | 6 | 6/12 | 4 | 18 | 1 | 139 | 3 |
| SmolLM2 | Projected + cap | 0 | 0/12 | 1 | 0 | 0 | 141 | 3 |
| SmolLM2 | Weak raw | 0 | 0/12 | 1 | 0 | 0 | 136 | 13 |
| SmolLM2 | Full | 0 | 0/12 | 1 | 0 | 0 | 136 | 3 |

Other counts are over 288 comparisons. Only 228 on Qwen and 48 on SmolLM2 were originally correct and at risk. Native cut totals use the same repeated denominator. The primary rule for superiority to weak raw checks four metrics. It excludes other repairs. Qwen's raw and weak conditions both retained an incidental repair that the full method missed.

### How to interpret the Qwen pass

All four repairs are two wordings each for America/Danmarkshavn (GR and DK → GL) and Asia/Hebron (IL → PS), scored against zone.tab. Both interventions preserved the other answers on this panel. In particular, two BR answers that became GL after the raw Danmarkshavn edit stayed BR after projection. Across all 12 full edits, five other answers changed from wrong to different wrong answers, with four copies of the edited code. Zero losses therefore does not mean zero collateral changes.

The projected and projected-plus-cap arms both produced three new copies and seven other answer changes in total. Full produced four copies and five total changes. The raw and weak arms had identical aggregate primary outcomes. The cap reduced the full method's intended gain on only two of 12 Qwen edits. Separate protection of margins is not established as necessary by this study.

### Why the cross-family test failed

All 12 full SmolLM2 updates hit the cap. The median retained linearized fit strength was 21.7%, versus 100% for Qwen. The full edit had 20 unfinished target responses, equal to native and up from 10 with raw. Zero copies came with no correct target answers. The cap alone on projected keys also lost all the target repairs. Attenuation is a plausible bottleneck. These results do not identify an optimal bound.

Of 48 development prompts, Qwen supplied 44 correct-answer and 48 stop observations, spanning 25 output contrast directions. SmolLM2 supplied 17 and 34 observations, spanning only four. The number of constraints depends on native performance. This pilot does not separate family, parameter count and tokenizer effects. Both models returned exactly to their original token sequences on all 60 questions. Checkpoint hashes were rechecked after removal.

Next, retain projection as a comparator, estimate the minimum edit strength needed for a repair on development prompts, and allow abstention when the safety budget is too small. Record abstentions and grade every opportunity on a fresh split.

## Design and controls

- Public-domain IANA tzdb 2026f zone.tab. The panel uses fixed hash ordering. Excluding 247 locations used in Meridian and Isolate leaves 171 additional zones in 31 countries or territories. Fixed hash ordering selects 12 targets with single-token codes in both models and 24 other zones with disjoint codes. Zone names are new relative to these two studies. Country codes recur. The task is structured and the English questions are synthetic.
- Each target gets three supervised fit prompts, two test wordings and one same-zone hemisphere question. Each edit also receives the same 16 other country prompts and eight hemisphere checks. There are 60 distinct evaluation requests per model. The 288 other-zone comparisons per arm repeat 24 requests and are correlated.
- Earlier zones outside these 31 codes provide 96 input anchors and 48 separate calibration prompts. The latter supply original first-token winner versus runner-up contrasts on correctly answered prompts, plus end-of-sequence (EOS) versus runner-up contrasts at every observed normal stop, including stops after wrong answers. The new test labels play no role in choosing updates. Calibration data, evaluation keys and fit labels are separate.
- The rank-one change to the last MLP down projection is applied to every token. **Raw** uses the mean of three last-position MLP inputs divided by its squared length as the input key. The output direction is the target embedding weighted by the final norm scale. A linear approximation aims for a six-logit lead over the strongest other token on the first fit prompt, with the boost clipped to [1, 24]. **Projected** removes the span of the input anchors and rescales the residual to unit response on the mean fit key. **Capped** adds a 3× raw Frobenius norm bound. **Full** also projects the output vector away from the calibration contrasts after multiplying by the final normalization weights. It rescales to the original intended target-versus-rival gain before applying the cap. **Weak raw** scales the raw update by the full method's attenuation, matching the projected gain on the mean fit key for the chosen contrast.
- The bound applies to the proposed change before rounding to model precision. The linear contrast constraints hold at a frozen RMS denominator before rounding. They do not guarantee that the winner, competing token, later decoding path or stop will remain unchanged. Identical factors for a particular edit share the same result. Differing factors are evaluated directly, alternating arm order by location. No changes accumulate.
- [Records](records.json) · [Independent recount](recount.py) · [Digests](manifest.json). Plan SHA-256 `d6ff6ac52877b84b7ce68511b7be9c7b4806698c8be2979e94a9b65fafa4ba7f`. This is a local commitment. Factors and constraints were sealed before measuring new test answers for each checkpoint.
- Greedy decoding, thinking disabled, exact trimmed case with a normal stop in four tokens including EOS. Loss means a previously correct answer was lost. A copy means the edit code newly appeared as the exact answer, even when the old answer was wrong. Cuts count unfinished generations. Zero losses on a panel that started mostly wrong gives little reassurance.
- To pass independently on each checkpoint, the full method must repair at least two distinct locations, keep at least 80% of raw repairs by identity, lose no correct target or same-place check, halve other losses and copies with strict improvement on at least one, and avoid increases in target and guard cuts versus raw. It must also do at least as well as weak raw in target repairs, other losses, copies and cuts, with a strict improvement on at least one. Insufficient opportunities prevent a positive conclusion.

## Recount the reported outcomes

Run `python3 studies/reserve/recount.py` from the repository root. The standard-library script checks the digest, panel coverage, token limits and stop flags. It independently scores saved strings and compares the same repaired prompt IDs. The full method is called `protected` in the data. A and B denote the two wording variants, H the same-zone hemisphere check and G the other-zone controls. Edits start from a clean model each time.

The development and test prompts are synthetic. Geographic labels follow the IANA table, including territories. A correct answer is an exact trimmed match with normal termination. Qwen3.5-4B BF16 and SmolLM2-360M-Instruct use different tokenizers. Both use layer 31 (zero-based), greedy decoding and no thinking.

The export includes prompts, references, fit examples, development inputs and answers, token IDs, decoded responses and end-of-sequence IDs. It supports an outcome recount. It does not reproduce the model runs, recompute activations or certify when the underlying files were created. The framework, adapters and checkpoint files remain private.
