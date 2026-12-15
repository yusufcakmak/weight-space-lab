# We Could Read All 52 Targets. We Still Couldn’t Edit Them Safely.

*What two language models taught us about the limits of weight-space programming.*

Qwen3.5-4B got 37 out of 52 control questions right. We switched on a small intervention. It got 37 out of 52 right again.

Here are two responses hiding inside that perfectly flat result.

**Lithuanian** went from “ltu” to “lit”. That fixed an error.

**Latvian** went from “lav” to “lat”. That broke a correct answer. In the [ISO 639-2 table](https://www.loc.gov/standards/iso639-2/php/code_list.php), “lat” means Latin. A catalog could accept that value and silently file a film under the wrong language.

Across those 52 controls, six wrong answers became right and six right answers became wrong. You can inspect [the individual responses](https://github.com/yusufcakmak/weight-space-lab/blob/main/experiments/lexicon-model-check/cross/answers.csv) in rows AG19 and AG16. I’ve trimmed whitespace here.

That was the second surprise. The first was how easily we could identify every target the intervention had been trained to promote.

![Qwen3.5-4B identified all 52 trained targets. On 104 primary prompts it fixed 19 answers and broke seven.](readout.png)

*Each row removes one direction. Each column tracks a code. Green means its score fell. The matrix shows one 26-code panel. The totals cover both panels on Qwen3.5-4B.*

## A reader asked about the mixture

After [my previous article](https://medium.com/@yusufcakmak/why-52-52-was-the-wrong-place-to-stop-41fc39d458de), [Abdul M. asked](https://abdul-m.medium.com/how-were-the-26-directions-weighted-in-the-mixture-fab14fc8af8a) how we weighted the 26 directions. That question suggested a useful experiment. Take one direction out. Can we tell which code went missing without asking the model a single question about languages?

In the earlier experiment, 52 meant two questions about each of 26 languages. Here, **52 means 52 distinct trained codes**. We split them into two panels of 26 and fitted each panel separately on Qwen3-8B in 4-bit precision and Qwen3.5-4B in BF16.

Each direction is a list of numbers learned with supervision, including eight positive wordings per language. We averaged the 26 directions with equal coefficients and scaled the result to 1.25 times their median length. Every prompt in a panel received the same vector. Removing one direction and restoring the total length also changed the weights of the remaining 25.

We added the vector to a feed-forward layer’s output at the final prompt position, at layer 30 on 8B and layer 27 on 4B. The saved model weights stayed untouched. This is a reversible intervention during inference, one step in our work toward a framework for testing model updates.

## A robin, a trout and 52 correct identifications

“Which animal has feathers?” was one of 12 unrelated questions. The choices were a robin and a trout.

We measured how removing each direction changed the model’s scores for possible first tokens. We ranked all three-letter lowercase strings that encoded as a single token by their average score drop across those questions. The candidate lists contained 2,598 strings on 8B and 3,338 on 4B.

**The intended code ranked first for all 52 directions on each model.** Restricting both lists to the same 2,596 candidates gave the same result.

Then a simpler check tied it. Passing the fitted directions directly through the model’s output layer also identified all 52 codes on both models. The labels were supplied during fitting. We had measured how legible those learned directions were. This gives us no evidence of recovering hidden facts from pretraining.

## How much did the question matter?

A direction that raises the score for “snd” everywhere would be easy to read and risky to use. We wanted to know how much extra influence a direction had when the user actually asked about its language.

For each code we compared removing its own direction with removing the other 25, one at a time. We centered scores against the panel’s 26 codes. Then we compared the effect on its two matching questions with the average on the other 50.

![The additional effect measured 0.727 and 0.618 logits on 8B, and 0.511 and 0.233 on 4B.](context.png)

*We required an average extra effect of at least 0.5 logit in each panel, alongside the other protocol checks. A logit is a model score before conversion to probabilities.*

The last panel explains the partial replication. On 4B panel B, removing the matching direction had a substantial effect on the right questions, 1.590 logits. It also had a large effect elsewhere, 1.357. That left just **0.233**.

None of 99,999 shuffled assignments matched the observed contrast. The association was detectable, yet it missed the size we had specified in advance. Both facts belong in the result.

## What happened when the model had to finish?

We asked two English questions per target and required the exact lowercase code after trimming whitespace, with a normal stop within six tokens. The test prompts omitted the answers.

**Qwen3-8B** went from 68 to 87 correct out of 104. It fixed 21 answers and broke two.

**Qwen3.5-4B** went from 69 to 81. It fixed 19 and broke seven. On both questions about Sindhi, the correct “snd” became “sin”.

A shuffled vector of equal length scored 66 on each model. Removing the intervention restored the original token sequences on all 104 prompts per model.

We tried two more phrasings per target and 52 nearby controls. These controls asked about other languages that had served as negative examples during fitting. Could we keep the intervention’s first token, then finish using the original model’s cached prompt state? This rescued one 8B control. It added no languages with both answers correct on either model. The six losses and six gains on 4B controls persisted.

## Could we spot the failures in advance?

After seeing the results, we split each panel in half by its context score. We then counted repairs on the separate phrasings, using only questions the original model had missed as the denominator.

![The higher-scoring half repaired a smaller fraction of original mistakes on both models.](../../experiments/lexicon-repair-check/context-and-repairs.png)

*The higher half repaired 11 of 21 errors versus 9 of 13 on 8B, and 9 of 19 versus 10 of 17 on 4B.*

All six new **target** errors across the two models on those phrasings fell in the higher half. These were separate from the six control losses in the opening. They involved just four codes. On the original phrasings, the pattern was weaker, six of nine.

This split was exploratory. We reused the same languages across two related models, fitting new directions for each. The models also differ in architecture, tokenizer and precision. We cannot attribute the difference to size alone or use this score as a validated warning system.

## What I would require before shipping an update

Imagine updating a catalog assistant between model releases. An engineer might verify that the new codes are present and that average accuracy improved. A librarian still needs to know which existing records the update could misclassify.

That is the next test I want for Weight Space Lab. Freeze a rule for when to withhold an intervention, then try it on fresh labels. Count how many new mistakes it prevents and how many useful repairs it sacrifices. Compare it with a simple lookup table. For standardized codes, lookup is a strong practical baseline.

Until then, I’d put one question next to every accuracy number in an update report. **Which answers did we lose?**

[Read on Medium](https://medium.com/@yusufcakmak/we-could-read-all-52-targets-we-still-couldnt-edit-them-safely-935b937b4c5b) · [Explore the study and reproduce the counts on a CPU](https://github.com/yusufcakmak/weight-space-lab/tree/main/studies/read-vs-repair) · [Weight Space Lab](https://github.com/yusufcakmak/weight-space-lab) · [Yusuf Çakmak](https://x.com/yukocan)

*I used OpenAI Codex to help implement and check the experiments, draft the article and generate the figures from the recorded measurements.*
