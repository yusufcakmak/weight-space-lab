# Weight Space Lab

**Can we correct one answer in a language model and predict which other answers will change?**

We test small, reversible weight edits and temporary changes to model activations. We compare complete answers before and after each intervention, count both repairs and regressions, and check what happens when we remove the change.

[Interactive lab](https://yusufcakmak.github.io/weight-space-lab/) · [Research archive](studies/) · [Experiment files](experiments/) · [Yusuf Çakmak](https://x.com/yukocan)

## Latest test · [Reserve](studies/reserve/)

We edited one time zone at a time and asked for its country code in two ways. The same protection rule had very different effects across model families.

| Checkpoint | Native | Raw edit | Full method | Other losses, raw → full | New copies, raw → full |
|---|---:|---:|---:|---:|---:|
| Qwen3.5-4B | 20/24 | 24/24 | 24/24 | 3 → 0 | 17 → 4 |
| SmolLM2-360M | 0/24 | 12/24 | 0/24 | 7 → 0 | 53 → 0 |

On Qwen, four repairs came from **two locations**. A simpler projection matched the target score. On SmolLM2, protection eliminated **all 12 repairs** made by the raw edit.

Each edit reused the same 24 other-zone questions. A loss means a previously correct answer became wrong. A new copy means the model started returning the edited country code on another zone. These comparisons share prompts and can overlap.

[Method and limitations](studies/reserve/README.md) · [Paired answers](studies/reserve/records.json) · [Recount script](studies/reserve/recount.py)

## Three findings that shaped the work

| Question | Finding |
|---|---|
| [Can perfect scores hide damage?](experiments/lexicon-replication/) | Two conditions scored 52/52 on targets. One lost 31 previously correct controls. |
| [Can we anticipate losses?](studies/balance/) | A rule caught 61 of 62 regressions in replay. Only 61 of 832 warnings corresponded to a loss. |
| [Can we limit score drift?](experiments/atlas-margin/) | Protecting selected margins reduced average drift by 52.4% on a fictional route task. Two correct route answers still broke. |

## Check the evidence

Run `python3 studies/reserve/recount.py` from the repository root to verify the recorded Reserve results without a GPU. This recount uses saved answers. The [archive](studies/) links to earlier methods, controls and limitations.
