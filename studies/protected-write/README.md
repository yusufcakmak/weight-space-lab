# Can a weight update preserve its effect on another phrasing?

**Both models failed this layer check.** A single update closely matched the intended change on the inputs used to construct it. On other phrasings for the same 12 identities, even reducing the original update by 10% gave a closer match.

| Model | Fit distortion | Reserved distortion | Reserved distortion at 90% strength | Residual on fitted controls | Residual on separate probes |
|---|---:|---:|---:|---:|---:|
| Qwen3.5-4B | 1.65% | 152.62% | 10.09% | 0.38% | 90.11% |
| SmolLM2-360M | 2.99% | 334.41% | 10.44% | 0.56% | 92.16% |

Lower is better in every column. The uniform baseline also missed the 10% reserved target limit. These values describe movements in a layer. We generated no answers and learned nothing here about how often the model would name the right city.

## What was measured

For each model, the reference was an earlier joint update for 12 ISO identities. We reconstructed it on CPU and compared all six conditions against that same reconstruction. The original base weights matched the saved fingerprints. The reconstructed edited weights differed in bytes from the earlier Metal run.

We used normalized inputs to the layer 31 MLP down projection at the first answer step. A minimum-norm solution was asked to reproduce the reference shift on six inputs for each identity and cancel it on 120 protected inputs. We tried one fixed matrix per model with no prompt-dependent routing. We applied each change to a BF16 copy in memory, measured its realized effect and checked restoration locally.

The reserved panel contains six more inputs per identity. The original reference used all 144 target inputs. The other 108 probes cover ISO codes outside the target set and previously served as calibration inputs for another experiment. This is development evidence. The [sealed test pool](../../registrations/) was not used.

## Reading the numbers

For each input, let **J** be the change in layer output caused by the reference and **S** the change caused by the candidate. We measure the norm of the whole panel, with the vectors stacked as rows.

- **Target distortion** is ‖S − J‖ / ‖J‖. An unchanged matrix has 100% distortion. A change in the opposite direction can exceed 100%.
- **Residual** is ‖S‖ / ‖J‖ on inputs we wanted to protect. We also counted individual probes that moved more than with Joint. This happened on 31/108 probes for Qwen and 46/108 for SmolLM2.
- **Size** compares the norm of the realized weight change with that of Joint.

The local plan required at most 10% pooled reserved distortion, 20% per identity, 5% residual on fitted controls, 50% residual on separate probes and 125% of the reference update norm. Probe residual also had to beat scaling Joint to 90%. Both models had to pass and the original matrices had to be restored. These are engineering limits. This study had no public preregistration.

## Recount offline

```sh
python3 studies/protected-write/recount.py
```

The [evidence](evidence.json) contains squared norms, aggregated by identity for reserved inputs and recorded individually for the 108 probes. The [recount](recount.py) pools squared norms before taking a square root, checks the no-op and reference rows and recomputes the rejection for each model. It uses the Python standard library.

The six rows cover an unchanged matrix, the CPU Joint reference, 90% strength, projection alone, an earlier scaled protected update and the new constrained solution. The two executions through the terminal and Studio produced identical result files on one machine and count as one measurement. The `source` digest refers to that local result. Scalar summaries allow score verification. They cannot independently verify the inputs, the underlying matrix operations or the reported rollback.

[Back to the study index](../) · [Project overview](../../)
