# Atlas evidence pack

The three studies used a local frozen Qwen3-8B 4-bit checkpoint. No weights are bundled. All paths below are relative to the repository root.

## Research trail

1. [Atlas Loop](../../atlas-loop/protocol.md) starts from the reversal problem. After scoring, we noticed a large gap between correct first tokens and complete answers.
2. [Atlas Stop](../protocol.md) tests that diagnosis on two new cycles with a shared learned end-of-response vector. Both passed the stopping test and failed the broader acceptance test. The 48 control prompts repeat across the two maps.
3. [Atlas Bias](../../atlas-bias/protocol.md) directly tests the +28 alternative selected after examining Stop margins. It scored higher on the new route questions and lower on controls. Two of five extra route answers involve the same edge.

All four maps reuse the same 24 names. Each map has 24 distinct edges absent from the other maps. The original Qwen checkpoint is fixed. The fit uses training examples with the correct destinations. The evaluation prompts use new wording. Each map in the last two studies has two forward prompts per edge. Each response has a six-token budget including EOS. Exact scoring ignores punctuation, case and spacing. One alias for San José is accepted in Atlas Stop. Blank or length-limited responses fail.

## Inspect without a model

Run with Python 3.11 or newer, assertions enabled.

    python3 experiments/atlas-stop/review/fixtures.py
    python3 experiments/atlas-stop/review/audit.py

The first command regenerates nine synthetic input files in a temporary directory. The second reads five logged runs and recomputes group scores from token IDs, stop conditions and recorded text without importing the original scorers. It checks repeat equality, route keys, zero edits and local seals. It reports deep=false because the original tokenizer and model files are absent. The supplied recount.json is the deep run from the original machine.

Each run directory contains the raw answers, seals, candidate digests, restoration checks and original scores. Use [pairs.csv](pairs.csv) for paired answers across conditions. World numbers in CSV start at one, JSONL indexes start at zero. Studies use different arm codes. Read each protocol before comparing arms. The exploratory bonus sweep is an offline calculation on Atlas Stop. The locked +28 result in Atlas Bias is a direct model run. The first-token-only baseline is a hypothetical truncation, exempt from the normal EOS requirement.

## Deep audit and model rerun

Alongside weight-space-lab place wsp-lab/models/qwen3-8b-mlx-4bit with the exact checkpoint and tokenizer files identified in seal.json. The original runner expects an existing empty lock file at wsp-lab/.model-run.lock. Use the versions in seal.json. The deep audit requires transformers and the original model files but no GPU. From weight-space-lab run

    python3 experiments/atlas-stop/review/audit.py --deep

On Apple Silicon with MLX, for a new run use an unused number and run one study at a time. Keep the sealed inputs intact. For example

    cd experiments/atlas-bias
    python3 test.py 3
    python3 score.py 3

The scripts cap MLX memory at 10 GiB, require over 4 GiB free disk and set a 1,200 second alarm. The bundled scripts are the actual archived files. No new result directory is overwritten. The originals use Turkish and English protocols.

Repeated runs on the same machine establish reproducibility in that environment. The hashes are local records without third-party timestamp attestation. This archive does not include any independent replication.
