# Weight Space Lab

**Can we change one answer in a language model and predict which other answers will change with it?**

Weight Space Lab is an independent research project by [Yusuf Çakmak](https://yusufcakmak.github.io/weight-space-lab/author/). We study *weight-space programming*, translating a desired change in behavior into a small, reversible change to a model’s parameters. We also test temporary interventions during generation to learn which signals matter.

[Explore individual answers](https://yusufcakmak.github.io/weight-space-lab/) · [Learn the concepts](https://yusufcakmak.github.io/weight-space-lab/field-guide/) · [Browse studies](studies/) · [Replicate a result](https://yusufcakmak.github.io/weight-space-lab/replicate/)

## Where the research stands

| Question | What the evidence supports |
|---|---|
| Can we reproduce a published edit? | [CounterFact calibration](studies/calibration/) matched the GPT-2 XL reference within predefined margins. [RippleEdits](studies/null-controls/#does-our-harness-reproduce-the-rippleedits-table) did not: both registered attempts failed, the second by half a point on one of three splits. |
| What does a benchmark average show? | On one RippleEdits split, [a rule that never reads the question](studies/null-controls/) averages 58.8 points and ROME 63.0. ROME’s advantage is in three of the six criteria. |
| Can a single matrix preserve twelve changes? | [Protected write](studies/protected-write/) missed the limits on both models. Even a uniform reduction in edit strength produced less distortion on the reserved inputs. |
| Can we anticipate damage? | [Balance](studies/balance/) flagged 61 of 62 regressions. Just 61 of 832 warnings corresponded to real losses. A simpler rule tied those totals. |
| Can we protect gains across model families? | [Reserve](studies/reserve/) kept all four Qwen repairs and lost all twelve SmolLM2 repairs. The four Qwen repairs covered two locations. |

The public archive contains selected evidence, scoring code and [registrations](registrations/). The development framework and checkpoints are private. The next benchmark pool is sealed. No result on that pool is reported here.

## When an edit fails on a new phrasing

In [Protected write](studies/protected-write/), we asked one matrix to reproduce an earlier edit on 72 inputs and leave 120 other inputs alone. The fit looked close. On 72 other phrasings of the same facts, the change diverged sharply from the reference.

| Model | Distortion on fitted inputs | Distortion on reserved inputs | Limit on reserved inputs |
|---|---:|---:|---:|
| Qwen3.5-4B | 1.65% | 152.62% | 10% |
| SmolLM2-360M | 2.99% | 334.41% | 10% |

**We rejected this update before generating answers.** Distortion measures the size of the difference between two layer changes relative to the reference change. It can exceed 100%. The earlier reference used all 144 target inputs. This is a development check on reused identities. [Inspect the measurements](studies/protected-write/evidence.json) · [Recalculate the decision](studies/protected-write/recount.py)

## Comparison studies

### Null controls · How much can a rule pass without reading the question? · 23 Dec 2026

We scored ROME on the RippleEdits benchmark beside a rule that repeats the edited object for every question. **The rule earns most of ROME’s average, but it does not match ROME.** The three claims and their verdict rules were registered before the run’s 735 edits.

| RippleEdits `recent`, 375 edits | Echo rule | ROME |
|---|---:|---:|
| Average, six criteria | 58.8 | 63.0 |
| Average, five criteria with at least 20 cases | 50.6 | 62.0 |
| Three open criteria: ROME − echo | | +22.3 [18.0, 26.8] |

**The same run failed to reproduce the published table.** Recent and random passed. Popular was 10.51 points from the paper’s mean, against a limit of 10. The comparison therefore describes our ROME runs, not the published rows. [Read the result](https://yusufcakmak.github.io/weight-space-lab/null-controls/) · [Methods and limits](studies/null-controls/) · [CPU recount](studies/null-controls/recount.py)

### Calibration · Does our harness reproduce a published result? · 20 Dec 2026

Before making editing claims of our own, we required our CPU pipeline to reproduce both GPT-2 XL rows of [ROME](https://arxiv.org/abs/2202.05262)’s CounterFact table. Both rows met the tolerances we fixed before each run.

| Ours / paper | ES | PS | NS | S |
|---|---:|---:|---:|---:|
| Unedited, 7,419 records | 22.12 / 22.2 | 24.65 / 24.7 | 78.21 / 78.1 | 30.44 / 30.5 |
| ROME, 400 edits | 99.75 / 100.0 | 95.50 / 96.4 | 75.30 / 75.4 | 88.82 / 89.2 |

ES, PS and NS measure success on the edit, its paraphrases and neighboring facts. S is their harmonic mean. All six unedited metrics were within 0.95 points of the paper, against a tolerance of 1.5. For the edits, every 90% interval of (ours − paper) stayed inside its margin. Every edit was rolled back and checked by hash. This validates the measurement procedure for this comparison. [Read the result](https://yusufcakmak.github.io/weight-space-lab/calibration/) · [Protocol and deviation](studies/calibration/) · [CPU recount](studies/calibration/recount.py)

### PageSwap · Does a published weight permutation beat a prompt? · 19 Dec 2026

We tested two published page-swap adapters for Qwen3-8B against five criteria frozen before inference. **Both beat five matched random adapters, then lost to a three-shot prompt on every target panel.** Each broke five previously correct control answers.

| Held-out items | Random adapters | Adapter | Three-shot prompt | Rule program |
|---|---:|---:|---:|---:|
| SQL /48 | 0 | 30 | 38 | 48 |
| Math /62 | 0 | 36 | 51 | 62 |

The method under test is [PTE-TUNING](https://github.com/alesha-pro/weird-silicon/tree/063d4e43b0018a066648b13bc0c42a55a02f220c/02-pte-tuning) by alesha-pro. [Read the result](https://yusufcakmak.github.io/weight-space-lab/pageswap/) · [Methods and limits](studies/pageswap/) · [CPU recount](studies/pageswap/recount.py)

## When the first token is right

A document has an introduction in Galician and a conclusion in Sindhi. We ask Qwen3-8B for the three-letter language code of the introduction. It starts with `gl`, then drifts into an explanation. The correct answer is `glg`.

In **Span52**, we applied a learned direction as the model began its answer. For codes that take two tokens, we tested a second change using the same direction with its sign reversed. The model finished the Galician code and stopped.

![Span52 on Qwen3-8B. Of 52 two-token requests, 22 were correct before intervention, 41 after one pulse and 52 after two. Eleven additional answers were completed.](studies/span52/second-token.svg)

Across both code lengths, the model answered **99 of 104** target questions correctly. An external selector left all 52 control responses untouched. That preserved 22 correct answers and 30 mistakes.

**What did the model contribute?** A dictionary given the same selections answered all 104 targets correctly. The experiment shows that timing can change how the model completes an answer. Whether an edit can support a new inference without that selector remains open.

## Verify the archive

For one study, run `python3 studies/protected-write/recount.py` from the repository root. It needs only the standard library. To check the full archive with Python 3.12, run

```sh
make setup PYTHON=python3.12
make verify
```

The [evidence workflow](.github/workflows/evidence.yml) checks the site, registered file digests, scope audit and all eleven recounts on Python 3.11 and 3.12. Ten recounts use the standard library. [Read vs. Repair](studies/read-vs-repair/) also uses NumPy, pinned here to 1.26.4.

Recounts operate on saved evidence. Some studies supply individual answers. Others publish summary statistics. Each study explains which checks are possible. The site check accepts only numerical roundoff up to a relative or absolute tolerance of 1e-12 in `data.js`. Labels, counts, types, array order and source digests stay strict.

<details>
<summary>Reading, citation and replication</summary>

- Read the field guide on [Medium](https://medium.com/@yusufcakmak/what-is-weight-space-programming-c0fc6eed8e7f) or download the [illustrated PDF](docs/field-guide/Weight-Space-Programming.pdf).
- Browse the [experiment files](experiments/) for earlier protocols and saved responses. The [Scope Audit dataset](https://doi.org/10.5281/zenodo.25328152) includes 936 outputs and offline scoring scripts.
- Cite the relevant study and evidence revision using the [research notes](https://yusufcakmak.github.io/weight-space-lab/research/) or the [repository citation](CITATION.cff).
- [Report a replication or counterexample](https://github.com/yusufcakmak/weight-space-lab/issues/new?template=replication.md) or contact [Yusuf Çakmak](https://x.com/yukocan).

</details>
