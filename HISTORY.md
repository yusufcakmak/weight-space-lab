# Earlier experiments

**17 December 2026 · Evidence update.** The [paired scope recount](studies/scope-audit/#when-the-two-requests-disagree) separates new disagreements from losses in the archived 4B answers. The [8B follow-up](studies/direction-controls/) adds fresh generation and code-plus-stop probabilities. Both preserve the original scoring rules and historical records.

These are historical summaries. Each row uses its own prompts and scoring rules. The [Zoro study](experiments/zoro/README.md) and [three Meridian panels](README.md) include recorded answers and replay code. The earlier pilots below are historical context.

| Original experiment ID | Observation | Why we followed up |
|---|---|---|
| onepiece-4b-access-v1 | The 4B model got Chopper → reindeer right 3/3 times and reindeer → Chopper right 0/3 times. | Prompt direction mattered. |
| onepiece-lexical-probe-v1 | A Chopper edit gained 3/6 near calibration wording and 1/6 without the keyword. | Test varied wording and include lexical traps. |
| onepiece-8b-baseline-v1 | On 24 selected questions, Qwen3.5-4B BF16 scored 11 and Qwen3-8B 4-bit scored 18. The latter missed all five Zoro items. | Architecture and quantization changed along with size. |
| onepiece-8b-thinking-confirm-v1 | Across three target formulations × two draws, thinking off scored 0/6 and thinking on scored 4/6. Both got six controls right. | Include thinking as a separate baseline. |
| zoro-protected-rank1-v1 | On eight held-out phrasings, original 0, edit 6, three random directions 0 each, thinking 4 and ten examples 8. | A strict name-only metric hid a new false Emperor claim in an unfinished explanation. |
| zoro-astra-qwen-v2 | The same frozen edit repaired 20 target answers and lost two correct controls. | Review paired changes and report long answers separately. |

The last evaluation uses new wording, uniform answer instructions and a different thinking budget. All prior panels were already consumed. The experiments do not form a single pooled benchmark.
