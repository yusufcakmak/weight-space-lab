# Which answers did the switch protect?

**16 December 2026 · Follow-up to Study 17 · Qwen3.5-4B BF16**

[Explore the pairs](https://yusufcakmak.github.io/weight-space-lab/scope-audit/) · [All 936 generated answers](answers.json) · [Recount](recount.py) · [Original study](../../experiments/lexicon-replication/)

A cataloguer lists Basa as the original language and Hawaiian as the translation. Ask for the original and all three configurations answer `bas`. Ask for the translation and the native model answers `haw`. With the intervention always on, it answers `hau`. With the external check, it answers `haw`.

## Cite the dataset

Çakmak, Y. (2026). Which answers did the switch protect? A paired scope audit on Qwen3.5-4B (180c1a06c) [Data set]. Zenodo. [DOI 10.5281/zenodo.25328152](https://zenodo.org/records/25328152)

[Download the archive from Zenodo](https://zenodo.org/records/25328152) · [BibTeX](../../docs/scope-audit/cite.bib) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The archive covers this follow-up and includes the Study 17 reference files used by the recount. Extract it and run the two commands at the end of this page from the archive root to check the saved outputs offline.

## Switch the requested role

We kept the two names in each of 26 new English scenes and asked separately for each language’s ISO 639-2 terminology code. One name belongs to the 26 fitted mappings. The other lies outside that set. Across the 26 scenes, each name appears in only one pair. The codes are real [Library of Congress records](https://www.loc.gov/standards/iso639-2/php/code_list.php). An AI assistant wrote these synthetic prompts without seeing model outcomes. It knew which role to request. No user traffic was sampled.

| Correct answers | Native | Gated | Forced on |
|---|---:|---:|---:|
| Fitted language | 16/26 | 26/26 | 26/26 |
| Other language | 17/26 | 17/26 | 3/26 |
| Both requests in a scene | 13/26 | 17/26 | 3/26 |
| Across requests | 33/52 | 43/52 | 29/52 |
| Repairs / new errors vs native | — | 10 / 0 | 10 / 14 |

The locally fixed pass criterion required positive net target gain, zero previously correct answers lost under the gate and two correct name choices in every scene. **It passed on this panel.** The external selector picked the requested language 52 times, with zero skipped checks and zero ties. It disabled the intervention on all 26 controls. The nine existing control mistakes survived too. Of the 14 newly wrong forced answers, 11 were fitted codes for languages absent from the question. None was the code for the other language in the question.

### Could a shortcut explain this?

- Always pick the only fitted name. This solves all 26 targets and zero controls. It also solves every code request on the separate target-only wording panels below. Target accuracy alone cannot tell us whether the role was understood.
- Keep the measured selector, look up one of the 26 fitted codes and fall back to the original answer otherwise. **43/52**, with the same trimmed answers on all 52 requests as the gated intervention. This is a retrospective comparison using the saved choices. It demonstrates no advantage for the intervention over this simpler method here.
- Supply the same selector with all 52 correct mappings. **52/52**. This reference has extra information about the controls. It is an upper bound for a table with this coverage.
- Score against a deliberately wrong key by shifting answers forward by one pair within each role. All three conditions score 0/52. This checks the scoring pipeline only.

## Change the wording

These five panels are a separate experiment. We knew the previous gate decisions and native code scores before comparing generated answers. We replayed the decisions and generated all three arms. D, E and O ask for a fitted code. N and G ask for a name and explicitly exclude the code. Each row has 52 requests about the same 26 fitted languages in two mention orders.

| Request | Gate on | Native | Gated | Forced | Forced repairs / losses |
|---|---:|---:|---:|---:|---:|
| D · ISO 639-2 | 52 | 32 | 52 | 52 | 20 / 0 |
| E · ISO 639 Part 2 | 0 | 33 | 33 | 52 | 19 / 0 |
| O · Three-letter terminology code | 0 | 25 | 25 | 48 | 23 / 0 |
| N · Name, code-oriented system | 52 | 50 | 49 | 49 | 1 / 2 |
| G · Same name requests, neutral system | 52 | 50 | 49 | 49 | 1 / 2 |

The literal trigger skipped the name-selection step for every E and O question. The old 33 versus 25 contrast compares two wordings with the intervention off. Forcing it on lets us compare answers to the same text. O omits the standard, so its intended key is less explicit. One native O answer hit the token limit and remains in the denominator. All other generations stopped normally. N and G share the same decisions and user text. Both lost Basa and Lamba and repaired Volapük. They repeat the same failures. No second independent replication is implied.

## When the two requests disagree

In a retrospective check, we paired E and O by language and role. Before forcing the intervention, only E was correct in nine pairs and only O in one. Eight of these ten disagreements became double successes. Two persisted. Two more appeared when E improved on a pair where both answers had been wrong. Neither form lost a correct answer.

| Request | Key | O original | O forced | E forced | Disagreement |
|---|---|---|---|---|---|
| C14 | pan | panjabi | panjabi | pan | Persisted |
| C22 | tat | tatar | tgl | tat | Persisted |
| A19 | snd | SIN | bas | snd | New |
| C19 | snd | bre | ile | snd | New |

Both Sindhi requests failed in O. Panjabi and Tatar each failed in one role. The shorter request also omits the standard, so this cannot isolate a single lexical cause. Run the recount with `--json` for all transitions under `skipped_pairs`. The two digits encode correctness in E and O, respectively.

## An earlier example in context

We also recounted the [original 3,120-row export](../../docs/study-17/comparison.csv). Among the 31 new 4B control errors in the always-on condition, only one produced the other language’s code, the opening Lamba example. Another 26 produced a different fitted code, and four fell outside the fitted set. The original study also tested the reversed role and two eligible languages. Its main target score alone cannot establish role sensitivity. The failure counts are unchanged.

## How these records were made

We used the same local MLX checkpoint, chat template and 490 calibration prompts as [Study 17](../../experiments/lexicon-replication/protocol.md). Both reconstructed factor digests matched the archived candidate. The new prompts had no exact calibration matches. The target mappings were supervised and reused. There was no pretraining contamination audit. The challenge rotated comparison names by nine places and alternated which language appeared first. Every challenge question used the literal identifier. The external rule first checks the text and catalog, then uses two A/B probes in opposite orders to select a name. The model never received the test answer key as a prompt.

The active intervention adds 1.25 times the selected vector at the last prompt position of layer 27’s MLP output. Selection uses the largest of 26 learned read scores. The stored checkpoint stayed fixed. Native, gated and forced arms each ran greedy generation with thinking off. We required an exact, case-sensitive answer after trimming outer whitespace, plus a normal stop within four tokens for codes or twelve for names, including the stop token. We checked model files before and after inference and replayed eight native examples following removal. The first run uses 260 conditions over 208 distinct user prompts. The second uses 52 new prompts. These rows are correlated.

We fixed both plans and scoring rules locally before their respective generations and sealed outputs before scoring. A local digest provides a check against later changes. There was no independent registration timestamp or third-party model replication. The public package supports a CPU recount of the recorded outputs. It includes neither model weights nor the private generation runner.

```sh
python3 -B studies/scope-audit/recount.py
python3 -B studies/scope-audit/test_recount.py
```

These observations concern a small, known catalog and controlled English prompts on one checkpoint. They do not establish a generally reliable editor, a unique mechanism or efficacy on real user requests. The [8B tag experiment](../tag-transfer/) has a separate task, model and denominator.
