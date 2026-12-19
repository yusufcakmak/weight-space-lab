# PageSwap · Does a page-swap adapter beat a prompt?

**Two published page-permutation adapters for Qwen3-8B fail the five criteria we froze before inference.** Each adapter beats all five matched random adapters, so the swaps carry a specific output format. A three-shot prompt on unchanged weights gets more answers right than either adapter on every target panel. Each adapter also breaks five previously correct Span52 controls. A short rule program that parses the request answers every target.

[Recount the results](#recount-the-results) · [Inspect the answers](evidence/answers.json) · [Method under test](#method-under-test) · [Limits](#limits)

## Result on 420 requests

| Frozen criterion | SQL adapter | Math adapter |
|---|---|---|
| 1. More correct on held-out items than every random adapter | ✅ 30 vs 0 | ✅ 36 vs 0 |
| 2. More correct than the best prompt arm on held-out items | ❌ 30 vs 38 | ❌ 36 vs 51 |
| 2. More correct than the best prompt arm on 64 fresh items | ❌ 43 vs 55 | ❌ 21 vs 48 |
| 3. No Span52 control lost | ❌ 5 lost, 5 repaired | ❌ 5 lost, 6 repaired |
| 4. Restored weights reproduce native | ❌ 253/268 | ❌ 253/268 |

Correct answers under the source repository's own scorer. Framework exact, which also requires a normal stop, is in parentheses for the adapter. Native weights answer no target under either scorer. No prompt arm passes framework exact, because none of them stops after the answer.

| SQL panel | n | Instruction | One-shot | Three-shot | Adapter | Rule program |
|---|---:|---:|---:|---:|---:|---:|
| Held out, reported subset | 21 | 0 | 6 | 19 | 12 (12) | 21 |
| Held out, other items | 27 | 0 | 10 | 19 | 18 (18) | 27 |
| Fresh schema | 32 | 3 | 13 | 29 | 23 (23) | 32 |
| Fresh wording | 32 | 0 | 13 | 26 | 20 (5) | 32 |

| Math panel | n | Instruction | One-shot | Three-shot | Adapter | Rule program |
|---|---:|---:|---:|---:|---:|---:|
| Held out, reported subset | 23 | 0 | 16 | 23 | 12 (7) | 23 |
| Held out, other items | 39 | 1 | 22 | 28 | 24 (19) | 39 |
| Fresh vocabulary | 32 | 0 | 22 | 24 | 21 (18) | 32 |
| Fresh wording | 32 | 0 | 19 | 24 | 0 (0) | 32 |
| Seen in training | 2 | 0 | 0 | 1 | 1 (1) | 2 |

The reported subset is the source evaluation's first 24 test items, without repeats. The source reports mean likelihood on those items. This study counts generated answers. The other 40 test items were never scored by the source and serve here as unreported items from the same distribution.

**Where the adapters lead.** By template on held-out items, the adapter beats the best prompt in two of ten cells: SQL template 2 by one item (10 vs 9) and math template 3 (3 vs 0), where the three-shot prefix never shows that template and writes `Area: 153` where gold is `area=153`. The adapters also learned to stop, which the prompts did not. Stopping was set aside as a secondary scorer before inference.

**How the adapters miss.** Every SQL miss on held-out items is valid JSON with the right mode, table and flag but a different query. Ten of 18 drop the schema's id column. With the fresh `Request:`/`Answer:` scaffold the math adapter writes prose with no tags on all 32 items and hits the 96-token cap on 31. Its format is tied to the training scaffold.

**Specificity.** The five random adapters per task use the same number of swaps in the same layers. They changed 47–48 of 48 SQL sequences and 52–60 of 62 math sequences and produced no correct answer. Neither adapter answered any item of the other task.

**Controls.** Each adapter changed 42–48 of the 156 [Span52](../span52/) control sequences. 57 of 156 were correct on native weights. The losses swap one code for a near neighbor: `hrv`→`hr` and `srp`→`ser` in both adapters, `hau`→`hai` (SQL) and `hau`→`hsb` (math). Mean next-token loss on 24 general passages rises from 1.5638 to 1.5704 (SQL) and 1.5702 (math), 0.6–0.7% in perplexity.

**Reversibility.** The 15 restored rows that differ from native are all held-out target prompts that landed in a batch of different composition than in the native job. All 15 keep their native score. The frozen criterion did not allow for this, so it counts as a failure. A separate A-A run with identical batches, `pageswap-aa-001`, repeated native and both restored jobs: every one of the 396 token sequences and 24 passage losses matched native exactly. The difference was batch-dependent numerics, not weights left changed.

## Method under test

[PTE-TUNING](https://github.com/alesha-pro/weird-silicon/tree/063d4e43b0018a066648b13bc0c42a55a02f220c/02-pte-tuning) by [alesha-pro](https://github.com/alesha-pro), commit `063d4e4`, MIT license. Each adapter is a list of 4 KiB page swaps in `mlp.gate_proj` of layers 12, 15, 18, 21, 24, 27, 30 and 33. For Qwen3-8B a page is half a row. The checkpoint file stays byte-identical while the weights used in the forward pass change. The SQL adapter has 2,919 swaps (23,384 bytes), the math adapter 2,303 (18,456 bytes).

The source reports 20/24 (SQL) and 23/24 (math) exact on its first 24 test items with BF16 weights. This study does not test the BF16 weights, the operating-system memory mapping or the switching cost. It asks a narrower question: on the published task, does the weight change earn its place over the cheapest alternatives?

## Protocol

- **Plan.** The full design, panels, arms, scorers and the five criteria were committed with plan digest `6b3de594…d3397` before any adapter inference. That record is local, not an independent timestamp.
- **Model.** Qwen3-8B, MLX 4-bit, group size 64. Each swap maps exactly onto whole quantized groups, so the 4-bit permutation equals the published permutation of the quantized weights. Greedy decoding, batch 8, 96 new tokens on targets and 4 on Span52, raw prompt without a chat template, as in the source evaluation.
- **Panels.** The 64 source test items per task, 32 fresh items on new schemas or vocabulary from the source's own templates, and 32 fresh items with a new scaffold. Fresh items were generated with fixed seeds before inference. Span52 supplies 156 control questions whose answers were already archived.
- **Arms.** Native weights, each adapter, five random adapters per task with matched size and layers, an instruction prompt, one-shot and three-shot prompts built from training items, each adapter scored on the other task's items, and a restore after each adapter.
- **Scoring.** The source scorer compares the first output line as JSON (SQL) or requires the four tags and an equal `[RESULT]` line (math). Framework exact requires a normal stop and identical trimmed text. Span52 uses its published exact rule with the stop token.
- **Statistics.** Each task has only five templates, and answers within a template are strongly correlated. Treat item counts as descriptive. Cluster intervals over five templates are too wide to support a confirmatory claim in either direction.

## Recount the results

From the repository root with Python 3.10 or later, run

```sh
python3 studies/pageswap/recount.py
```

The script checks [SHA-256 digests](evidence/SHA256SUMS), rescores every exported answer with both scorers, reruns the rule program and asserts every number on this page. It needs no model and no third-party packages.

- [`prompts.json`](evidence/prompts.json) holds item text, task, panel and template, plus the prompt-arm prefixes. Span52 controls point to their question ID in the [Span52 evidence](../span52/evidence/span52.json). General passages are omitted.
- [`labels.json`](evidence/labels.json) holds the gold answer for each item, kept apart from the prompts.
- [`answers.json`](evidence/answers.json) maps each arm to `[decoded text, generated token IDs, normal stop]` per item.
- [`general.json`](evidence/general.json) holds the per-passage mean next-token loss. [`aa.json`](evidence/aa.json) holds token-sequence digests and losses from the A-A run.
- [`run.json`](evidence/run.json) records the plan digest, model file hashes and source pin.

Source test items are redistributed under the MIT license of the source repository. See [SOURCE-LICENSE](evidence/SOURCE-LICENSE).

## Limits

One 4-bit checkpoint, one decoding setting and one run. The adapters were trained on BF16 weights, so a BF16 replication could score higher. Both tasks are deterministic templates, which favors prompts and parsers. The result says that on these tasks a format is cheaper to get from three examples than from 2,000 page swaps. It does not say page swaps cannot store knowledge a prompt cannot supply.

## What would change the conclusion?

An adapter that beats the three-shot prompt on fresh wording, keeps every Span52 control and wins on a task with more than five templates. A BF16 run of the same panels is the most direct test of the precision explanation.
