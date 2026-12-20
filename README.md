# Weight Space Lab

**Can we change what a language model knows and predict which other answers will change with it?**

Weight Space Lab is an independent research project by Yusuf Çakmak. We study *weight-space programming*, the idea that we can specify a change in a model’s behavior and translate it into a small update to its parameters. Our goal is to make those updates selective, measurable and reversible.

We also study temporary changes to the signals inside a running model. They let us test where and when an intervention matters before we try to encode it in the weights.

## When the first token is right

A document has an introduction in Galician and a conclusion in Sindhi. We ask Qwen3-8B for the three-letter language code of the introduction. It starts with `gl`, then drifts into an explanation. The correct answer is `glg`.

In **Span52**, we applied a learned direction as the model began its answer. For codes that take two tokens, we tested a second change using the same direction with its sign reversed. The model finished the Galician code and stopped.

![Span52 on Qwen3-8B. Of 52 two-token requests, 22 were correct before intervention, 41 after one pulse and 52 after two. Eleven additional answers were completed.](studies/span52/second-token.svg)

Across both code lengths, the model answered **99 of 104** target questions correctly. An external selector left all 52 control responses untouched. That preserved 22 correct answers and 30 mistakes.

**What did the model contribute?** A dictionary given the same selections answered all 104 targets correctly. The experiment shows that timing can change how the model completes an answer. Whether an edit can support a new inference without that selector remains open.

## Five questions guide the work

| Research question | What the experiments taught us |
| :--- | :--- |
| Does our harness reproduce a published result? | In Calibration, our pipeline matched both GPT-2 XL rows of ROME’s CounterFact table within tolerances fixed before the runs, across 7,419 records and 400 edits that were each rolled back. |
| Can we undo a weight edit? | In Atlas Margin, seven answers improved and two broke. Removing the edit restored the original token sequences on all 144 prompts. |
| Can we anticipate damage? | In Balance, a warning rule caught 61 of 62 regressions. Only 61 of its 832 warnings corresponded to real losses. A simpler rule tied those totals. |
| Does a published method beat a prompt? | In PageSwap, two published page-swap adapters beat matched random swaps but lost to a three-shot prompt on every target panel, and each broke five correct controls. |
| Does protection transfer across models? | In Reserve, protection kept all four Qwen3.5-4B repairs and lost all twelve SmolLM2-360M repairs. The four Qwen repairs covered just two locations. |

These studies use different tasks and checkpoints. The [research archive](studies/) explains each comparison, including the cases where a simpler method worked just as well.

## Inspect the evidence

Start with the [interactive field guide](https://yusufcakmak.github.io/weight-space-lab/field-guide/) for a worked example of a rank-one edit. In the [interactive lab](https://yusufcakmak.github.io/weight-space-lab/), you can compare individual responses before and after an intervention.

### Verify the public archive

Run `make setup PYTHON=python3.12` once, then `make verify` from the project root. This uses a dedicated `.venv` with NumPy 1.26.4. For the individual commands below, activate it with `source .venv/bin/activate`.

The [evidence workflow](.github/workflows/evidence.yml) checks the site, the scope tests and all nine recounts on Python 3.11 and 3.12. Eight recounts use the standard library. [Read vs. Repair](studies/read-vs-repair/) also requires NumPy 1.22 or later. The workflow uses 1.26.4. Run these commands in an isolated environment from the repository root.

```sh
python -m unittest discover -s tests
python build.py --check
python studies/scope-audit/test_recount.py
for name in balance calibration direction-controls pageswap reserve scope-audit span52 tag-transfer; do
  python "studies/$name/recount.py" || exit 1
done
python -m pip install "numpy==1.26.4"
python studies/read-vs-repair/recount.py
```

The site check tolerates floating-point differences up to a relative or absolute tolerance of 1e-12 in data.js. Types, labels, counts, order within arrays and source hashes remain strict. All checks use saved evidence.

To check the [Span52 results](studies/span52/) and nine earlier evaluations, run this command from the repository root with Python 3.10 or later.

```sh
python3 studies/span52/recount.py
```

The script checks the exported files and scores the saved answers without downloading a model. Repeating the original inference runs requires the private framework and local checkpoints.

<details>
<summary>Reading, citation and replication</summary>

- Read the field guide on [Medium](https://medium.com/@yusufcakmak/what-is-weight-space-programming-c0fc6eed8e7f) or download the [illustrated PDF](docs/field-guide/Weight-Space-Programming.pdf).
- Browse the [experiment files](experiments/) for earlier protocols and saved responses. The [Scope Audit dataset](https://doi.org/10.5281/zenodo.25328152) includes 936 outputs and offline scoring scripts.
- Cite the relevant study and evidence revision using the [research notes](https://yusufcakmak.github.io/weight-space-lab/research/) or the [repository citation](CITATION.cff).
- [Report a replication or counterexample](https://github.com/yusufcakmak/weight-space-lab/issues/new?template=replication.md) or contact [Yusuf Çakmak](https://x.com/yukocan).

</details>
