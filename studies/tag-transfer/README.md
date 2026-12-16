# Did the 12 repairs carry over?

**They did not.** Qwen3-8B went from 76 to 88 correct answers on the 104 questions that suggested the rule. On 52 new questions with reassigned tags, both the original model and the intervention scored 49. They missed the same three questions.

[Read the Medium article](https://medium.com/@yusufcakmak/we-fixed-12-answers-in-qwen-without-breaking-a-single-correct-one-then-we-tested-it-again-2a83881a76f9) · [Inspect all 260 questions and answers](answers.jsonl) · [Recount the results](recount.py)

| Task | Questions | Native | Intervention on | Repairs | New errors | Policy |
|---|---:|---:|---:|---:|---:|---:|
| Original lists, exploratory replay | 104 | 76 | 88 | 12 | 0 | 88 |
| New lists, reassigned tags | 52 | 49 | 49 | 0 | 0 | 49 |
| New lists, tags match ISO | 52 | 51 | 51 | 0 | 0 | 51 |
| Standard ISO code despite a conflicting tag | 52 | 14 | 12 | 0 | 2 | 14 |

Repairs and new errors compare the always-on intervention with native Qwen on the same questions. The policy explicitly uses native answers for ISO requests. That bypass preserved two correct answers and all 38 existing ISO errors. With the intervention on, `sun` became `snd` on I16B and `vol` became `volapük` on I25A.

## What the comparison tests

Each list contains **two eligible language names and two eligible tags** from the same [26 fitted mappings](../../experiments/lexicon-replication/source.json). Each row is requested in turn. Unlike the separate [4B scope audit](../scope-audit/)’s target-only questions with a single eligible name, membership alone cannot identify the requested row here. The tag questions supply the letters. A program that copies the requested row's letters and lowercases them solves every tag question.

An external parser reads the requested row and its language. It ignores the letters when choosing the intervention. The fixed condition adds a rescaled mean of 26 learned vectors at the last prompt position, at the layer 30 MLP output. The selected condition reverses the coefficient associated with the requested language. Other controls reverse the other row's coefficient, change only the vector length or restore the original length after the selected reversal. The checkpoint stays fixed.

We chose the rule **after seeing first-token results on the original lists**. The complete-answer replay used those same lists. Its 12 repairs came from just four of 13 language pairs. The follow-up fixed the rule before testing new lists and wording. It required four additional correct answers on reassigned tags, two more than each of the fixed, other-row and length-only controls, and zero new errors under the policy. At 49/52 only three repairs were possible. The rule also tied those controls. The repeated mappings and narrow templates limit conclusions about other tasks or general safety.

## Recount on CPU

Run `python3 recount.py` from this directory with Python 3.9 or newer. No dependencies, network or model are required. The script checks the export digest, expected IDs, both eligible names and tags, and the answer key reconstructed from each question. It reports paired changes and lists each changed correctness outcome.

Each JSON line preserves the question, expected answer, raw answer text and generated token IDs for six arms. The fields `native`, `fixed`, `selected`, `other`, `radial` and `normalized` follow the conditions above. The policy reuses recorded answers. It costs no extra generation in this recount.

The model was Qwen3-8B MLX 4-bit with thinking off and greedy decoding. The common system message was “Answer only with the requested code or letter. Do not explain.” A correct answer must match case after trimming outer whitespace and stop with token 151645 within four generated tokens. All exported answers stopped normally.

We checked the source manifests, matched the replay's first tokens with the original records and decoded the exported responses against the local tokenizer before export. The standalone recount uses the recorded text and checks the token sequence for a normal stop. It cannot independently regenerate predictions, authenticate timing or establish generalization.
