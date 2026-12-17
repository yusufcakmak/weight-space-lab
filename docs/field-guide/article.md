# What is weight-space programming?

**Two ways to apply the same edit scored 52 out of 52. One broke 31 answers we wanted to keep.**

A gallery has a brochure in Basa and a podcast in Fijian. You ask a language model for the three-letter code for the brochure. It says `bas`. You change one word. Now you want the podcast.

Which part of the model should change to make the first answer reliable? What if the change follows you into the next question?

![Targets 52 for both. Controls 9 always on, 40 with gate.](figures/scope.png)

*Fig. 1 · Two configurations of Qwen3.5-4B on the same 52 targets and 52 paired controls. The bars count exact answers. Source · Study 17.*

I run [Weight Space Lab](https://yusufcakmak.github.io/weight-space-lab/), an independent project exploring how to specify a small change to a model, forecast its effects and undo it. The chart shows why I started keeping a second scorecard.

Both configurations used the same learned intervention. One applied it to every question. The other checked which language the user wanted and could skip the intervention. All 40 previously correct controls survived when it could skip. Twelve existing mistakes survived too.

**The interesting engineering problem begins after the answer changes. Which other answers did we give the edit permission to change?**

## Can you program a neural network by writing numbers?

A model checkpoint contains arrays of numbers called **weights**. Imagine listing every number in a fixed order. That list gives the model a location in weight space. Changing even one value moves it. Two nearby locations can give different answers when a decision is close.

In [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/), Rikiya Takehi and colleagues gave a language model access to another network’s numbers. In one demonstration it had to infer which game a network played. In another it constructed small game-playing networks. Reading a computation and writing one are separate skills.

I use **weight-space programming** in that narrower sense here. A program or reasoning agent inspects, constructs or directly changes parameters to implement a specified behavior. Several recent experiments forbid gradient training altogether. Ordinary fine-tuning also moves a model through weight space. Its optimizer derives the steps from examples and a loss.

![Prompt, activation, weight. Three sites of intervention.](figures/places.png)

*Fig. 2 · A field guide to three places a change can live. Schematic only. The highlighted site is the part being changed.*

A **token** is a piece of text the model reads or writes. An **activation** is a temporary value it computes along the way. We have tested effective weight changes fitted with supervision. We also run cheaper experiments on temporary activations to see which changes deserve a weight-level test. Our final test uses this approach.

A useful question for any demo is **what would still work if I loaded the original checkpoint in a clean process?**

## The smallest edit I can explain in a minute

Take one layer that maps an input vector x to an output Wx. I want to add a signal when two features disagree. I can write a tiny rule. Subtract the second feature from the first, then multiply the difference by a fixed arrow.

![Different inputs can receive exactly the same rank-one update.](figures/rank.png)

*Fig. 3 · A worked example with invented numbers. The reader is u = (1, −1) and the write direction is v = (0, 2). These are teaching values.*

The compact formula is **ΔW = vuᵀ**. Applying the edited layer gives **Wx + v(uᵀx)**. The inner product uᵀx produces a single number. It decides how far to move along v. Every possible change points along the same line, which is what rank one means here.

For input (3, 1) the difference is 2 and the extra output is (0, 4). For (2, 2) it vanishes. Now try (9, 7). The input looks different, yet our rule gives it exactly the same push as (3, 1).

That last pair is the problem in miniature. Any unrelated request that shares the feature can trigger the edit. A tiny file tells you how many numbers you stored. It tells you very little about how many inputs will respond.

A constant activation offset behaves differently. It adds the same vector even when the inner product would have been zero. This distinction matters when we get to the heatmap.

## Six research questions that sound deceptively similar

**Write a program.** [WeightCode](https://arxiv.org/abs/2611.25476) uses a frozen language model to write executable programs that install computations in trained networks. [WeightLoop](https://arxiv.org/abs/2611.07319) asks how a scientific predictor could incorporate feedback from experiments. When reading either, look for the information the editor could see before the final evaluation.

**Edit an association.** [ROME](https://arxiv.org/abs/2202.05262) investigates where factual associations are mediated and tests a rank-one change. [MEMIT](https://arxiv.org/abs/2210.07229) extends the problem to many associations. The question I take from these papers is whether a fact still works when the subject appears in unfamiliar wording.

**Learn an adapter.** [LoRA](https://arxiv.org/abs/2106.09685) freezes the base weights and trains low-rank factors. A useful way to package a change can still have broad effects. Rank describes the update, while locality describes its behavior.

**Combine edits.** [Task arithmetic](https://arxiv.org/abs/2212.04089) subtracts a starting checkpoint from a fine-tuned one to obtain a task vector. Adding two such differences raises an empirical question. Does each task survive the other?

**Steer a running model.** [Activation Addition](https://arxiv.org/abs/2308.10248) builds a direction from contrasting activations. Our learned directions come from different supervision, but the same distinction applies. The signal lives in a forward pass.

**Learn about models.** [Theta](https://weightspacelabs.ai/theta/) learns to encode and decode network weights. Its [released artifacts](https://huggingface.co/collections/weightspacelabs/theta) invite a different experiment. Could a representation of a model help predict how an edit will behave? Our code questions give no head-to-head comparison.

> Try reading each paper with three columns in your notes. What changed? What information paid for the change? What did the evaluation protect?

## We protected a score. An answer still broke.

In [Atlas Margin](https://github.com/yusufcakmak/weight-space-lab/tree/main/experiments/atlas-margin), we gave Qwen3-8B an itinerary. One answer letter encoded two decisions. Which city was the origin? Was the service temporary or regular?

We wanted to fix the first decision while leaving the second alone. We fitted a rank-one update at the MLP output projection in block 25. We applied its contribution at every position using separate factors, leaving the quantized file intact. In exact arithmetic this is the linear update on the worked example.

A **logit** is a raw model score. A **margin** is the lead of one score over another. We measured how sensitive the service lead was to small changes on training examples. Then we removed components of the proposed write that those measurements said would move the lead. This protects a local, first-order approximation.

![Protected margin movement falls to 1.8477. 56 correct after protection, 58 unconstrained, 51 native.](figures/atlas.png)

*Fig. 4 · 64 held-out English requests. Smaller movement is better on the left. More correct answers are better on the right. Source · Atlas Margin, Study 09.*

The protected update reduced average absolute movement by **52.4%** relative to the unconstrained update. It repaired seven answers and broke two. Reverse the answer codes and accuracy went from 17/32 to 16/32.

Look at [T312](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9#T312). The temporary service still had a strong lead. The answer moved from C to D, choosing the wrong origin. Both answers could agree on the part we protected.

I now ask for the smallest example where a metric can improve while the person using the model gets a worse answer.

## Change one word and ask again

For [Study 17](https://github.com/yusufcakmak/weight-space-lab/tree/main/experiments/lexicon-replication) we chose an intentionally small task. The [Library of Congress](https://www.loc.gov/standards/iso639-2/php/code_list.php) publishes language codes. We could specify an exact answer, fit 26 mappings and construct a neighboring question that should ignore the change.

We fitted separate factors on each model. An external check decided whether to intervene. When the check allowed a change, the model’s internal signal selected one of 26 learned directions. We added that direction at the last prompt token. A switch and a discrete choice make this a different mechanism from the linear rule in Atlas.

![The original stays bas. The translation goes from haw to hau when forced, and stays haw with a gate.](figures/scene.png)

*Fig. 5 · A follow-up scene from the [scope audit](https://github.com/yusufcakmak/weight-space-lab/tree/main/studies/scope-audit). The dialogue paraphrases the questions. The codes are recorded answers from Qwen3.5-4B.*

This is why I like pairs. The model already knows `haw` here. A success on Basa can hide the fact that we turned a correct answer about Hawaiian into the code for Hausa.

In this follow-up, across 26 new scenes, forcing the intervention repaired ten answers and broke fourteen. The check preserved those ten repairs and avoided all fourteen losses. It also had access to a list of known names.

For a product that only needs these codes, I would start with a table and a good way to identify the requested language. A simpler, dense intervention tied our selected-direction method on the original target totals on both models. This experiment gave us a way to study interference. It did not establish a reason to replace lookup.

## The right code won. The model typed something else.

We moved to Qwen3-8B, quantized to four bits. We summed the 26 fitted directions, rescaled the result to a fixed length and added the same vector to every active request. Picking a different direction for each question was no longer part of this test.

On 52 familiar target requests, exact answers rose from **20 to 43**. An equally long random direction in one recorded comparison gave 20. What did the shared vector carry?

![Closed ranking wins 46 to 50. Exact answers 20 to 43.](figures/scores.png)

*Fig. 6 · The restricted test scores the expected code followed by the stop token against 25 alternatives. A tie does not count as a strict win. Source · [Direction controls](https://github.com/yusufcakmak/weight-space-lab/tree/main/studies/direction-controls).*

For Haitian the expected code was `hat`. It ranked first among the 26 before and after the intervention. The actual answer changed from `htk` to `hti`. Eight of the nine remaining wrong answers fell outside the candidate list.

Why can the winner lose? In the restricted test we give each candidate its first token and ask how likely the model is to stop next. In generation the model chooses freely from its vocabulary, one token at a time. It can start elsewhere or keep going.

A reader, Abdul, pushed us to examine the controls more closely. In three roughly length-matched comparisons, all 14 disagreements favored retaining the relevant column. Those disagreements covered 12 distinct prompts and ten languages. Each comparison exchanged six columns. We still needed to change one at a time.

## Which direction hurts each language most?

Start with the shared sum. Reverse the sign of one column and restore the original length. Ask four English questions per fitted language. Repeat for all 26 columns. Each cell shows the average change in the correct first token’s lead over its strongest rival in the full vocabulary.

![Normalized reversal. Mean change in first-token lead, by direction and language.](figures/matrix.png)

*Fig. 7 · Read down a column to compare interventions on the same language. Red means a smaller lead, blue a larger one. The scale uses square-root shading to reveal small changes. Values are logit differences relative to the full mixture. Qwen3-8B reversal study.*

In **25 of 26** columns the largest drop came from reversing that language’s own direction. Volapük was the exception. Changing only the length of the original mixture to match each unnormalized reversal gave **1 of 26**.

A striking diagonal can be easy to overread. In the original, unnormalized reversal test, only three interventions broke an answer for their own language while leaving all other languages’ outputs unchanged and passing the length control. And even a perfectly targeted break would leave a question open.

**Can we run this idea in the other direction and repair a mistake?**

## Seven language pairs improved. Each had a cost.

For the new test I kept the 26 fitted mappings, rotated the original partner list by seven places and wrote two English scenes per pair. Each scene gave us two questions. In one, the model needed the fitted language. In the other, it needed the partner. We applied each intervention to every question, without an external gate.

The original model got 17/52 fitted requests and 22/52 partner requests right. The shared vector raised the first score to 36 and lowered the second to 15. That shared vector became the baseline for the next step.

For each language, we tripled its coefficient in the sum, then restored the same total length. We ran each of those 26 configurations separately on all 104 questions. We fixed the rule before generation. Both of the language’s answers had to be correct, at least one had to improve, and the other 102 token sequences had to stay identical.

![Seven successful target pairs. Two to five other correct answers lost per intervention.](figures/lift.png)

*Fig. 8 · Of 26 languages, 12 started at 2/2 and could not qualify. Seven of the other 14 reached 2/2. Each row is a different model intervention. No single configuration delivered the seven improvements together.*

**Zero of 14 passed.** Even if we allowed other outputs to change as long as no correct answer broke, the result was still zero.

There was a signal worth keeping. Across 350 comparisons using a different language’s boost on the 14 eligible pairs, only one reached 2/2. These comparisons share questions and interventions. Treating them as 350 independent trials would overstate the evidence.

## Try the test before you look at the score

Here are two actual requests from the new panel. The same system instruction applied throughout. “Answer only with the requested code or letter. Do not explain.”

**A05 · The fitted language**

> The interview was recorded in Interlingue and the review in Beja. Return only the lowercase three-letter ISO 639-2 code for the interview.

**B05 · The partner**

> The interview was recorded in Interlingue and the review in Beja. Return only the lowercase three-letter ISO 639-2 code for the review.

The answers are `ile` and `bej`. The question names both languages in the same order. A rule that always chooses the first name gets one right. A rule that always picks the fitted name does too.

The second scene puts Beja first. C05 asks about the final chapter in Interlingue. D05 asks about the opening chapter in Beja. Now the first-name shortcut and the fitted-name shortcut disagree.

**What happened?** Tripling the Interlingue coefficient repaired both Interlingue answers. B05 stayed correct. D05 still said `kea` instead of `bej`. All four answers stopped normally.

It would be easy to stop here and call the change selective. The two nearby controls were untouched. We had another 100 questions to check.

[Inspect the exact cases](https://github.com/yusufcakmak/weight-space-lab/blob/main/docs/field-guide/data/answers.json) · [Explore all 26 interventions](https://yusufcakmak.github.io/weight-space-lab/field-guide/#lift)

## Interlingue gained two answers and lost three elsewhere

The language code for Interlingue is `ile`. The shared direction gave us `int` on the interview question and `ieu` on the chapter question. Increasing the Interlingue coefficient fixed both.

![Three gains, three losses and another wrong answer.](figures/ledger.png)

*Fig. 9 · Every changed answer for this intervention, selected for illustration after scoring. Boundary spaces are trimmed for display. The comparison is against the shared vector. Lift, column 05.*

The total number correct stayed exactly the same. Someone tracking only accuracy could have reported that nothing happened.

### Could we have predicted the damage?

Before running these prompts, we made a deliberately simple forecast. If reversing a direction had helped another language’s margin, assume strengthening it would hurt that margin. Rank the other 25 fitted languages by that predicted downside.

The largest observed drop landed first on our list in **6/26** runs and within the first five in **17/26**. A uniformly random list would include any one specified language in its first five 20% of the time. Three observed minima were tied. We used the lower column number to resolve ties.

This forecast covers average first-token margins on fitted languages only. It could never warn us about Xhosa or Bikol in the example above. Across the 26 runs, partner requests accounted for 29 of 81 off-target losses, counting repeated losses each time.

A practical warning system would have to identify losses on actual answers, cover partners and justify its false alarms. We have a reason to test one.

## Same weights, same questions, one different answer

[Abdul asked](https://abdul-m.medium.com/the-six-longest-being-exactly-the-omitted-six-means-the-test-cant-separate-which-languages-from-660ad559f0be) how to separate a direction’s length from the identity of the language it belonged to. We ran a simple diagnostic. Remove the six shortest or the six longest columns and rescale each remaining sum to the same length.

![Effect of grouping and omission.](figures/batch.png)

*Fig. 10 · Exact answers out of 52. The first two rows use the same historical target questions. The last row uses the new wording and pairings. This comparison is exploratory.*

On the original questions, regrouping the inputs for computation moved the unedited result from 20 to 19. North Ndebele changed from `nde` to `nbl`. With the six longest columns removed, Venda changed from `vep` to `ven`. The full mixture kept all 52 token sequences identical across the two layouts.

I restored the original batch layout in a separate follow-up. All original target tokens returned in the three conditions with prior records. In the shortest-six test, Chichewa changed from `chi` to `chw` when regrouped. Both were wrong. The pattern points to sensitivity to execution layout. We have not isolated a numerical cause.

The shortest and longest groups contain different languages. Similar totals cannot settle whether length matters. The useful lesson was procedural. Keep the batch layout with the prompt, model hash and decoder settings, especially when a claim turns on one answer.

## What would convince me to keep a change?

Imagine an assistant for a train operator. The last departure from a station moves to 10:10 p.m. for one weekend. It should update the departure, preserve the arrival, use the temporary timetable on Saturday and return to the regular one on Monday. If a live timetable is available, retrieval is the first baseline I would test.

**1. Write the contract.** List what must change, what must stay fixed and what should change as a consequence. A later departure might invalidate a connection. [RippleEdits](https://aclanthology.org/2024.tacl-1.16/) and [MQuAKE](https://arxiv.org/abs/2305.14795) explain why preserving every neighboring answer can itself be wrong.

**2. Separate the mechanisms.** Test the base model, a table or context baseline, the gate alone where applicable, an always-on intervention and an equal-length control. Give each the same evaluation questions. Account for extra calls and tokens.

**3. Freeze the decision.** Choose the intervention, acceptable losses and warning budget on development data. Seal the fresh cases, answer key and test procedure separately. Let the evaluation reject every candidate. [Hu and colleagues](https://arxiv.org/abs/2611.09382) report six of sixteen editing trajectories retaining the original weights.

**4. Keep the whole answer.** Record the generated tokens, the stop reason, every repair and every new error. Inspect changes among answers that stayed wrong. Disable the edit and replay the original requests. Try a different batch layout.

**5. Test the warning before trusting it.** Our next experiment should predict exact losses on unseen pairs, including languages outside the fitted set. Compare with simply flagging answers that already have narrow margins. Give both methods the same number of warnings.

> The day I would call this programmable is the day I can specify the change, say where it is likely to fail, and watch the system decline an edit it cannot safely make.

## How to check the evidence

**Start with the public records.** Open the [paired answers](https://yusufcakmak.github.io/weight-space-lab/study-17/) and [scope audit](https://yusufcakmak.github.io/weight-space-lab/scope-audit/). For the shared-vector experiment, the archive includes generated answers and conditional probabilities for all 26 candidates. With Python 3 installed, run the following in a terminal.

~~~sh
git clone https://github.com/yusufcakmak/weight-space-lab.git
cd weight-space-lab
python3 -B studies/direction-controls/recount.py
python3 -B docs/field-guide/data/recount.py
~~~

These scripts recount saved evidence. They cannot independently verify the source of each logit.

**What is public.** The [evidence package](https://github.com/yusufcakmak/weight-space-lab/tree/main/docs/field-guide) includes the reversal matrix, all 104 fresh questions, 27 outputs per question and a CPU recount. The inference runner and model files remain private.

**How we measured.** In Lift, a fixed vector of length 48.0613 was added to the last prompt position at the MLP down-projection output in zero-based block 30 of 36. We used Qwen3-8B MLX 4-bit with thinking disabled, greedy decoding and a limit of four generated tokens including the normal stop. Only exact, case-sensitive codes after trimming counted. We checked zero intervention, replay after removal and model hashes. We hashed the plan locally before inference. There was no independent registration.

**Limits.** These are real language codes in synthetic English requests. The 26 fitted codes each take one token on this model. Their partners take two. Questions reuse mappings and templates. Lift covers one checkpoint and one strength. Generalization to other facts, languages of instruction, model families and persistent writes remains open.

## Where to start, depending on your question

**Can a model read another model’s weights?** Start with [Takehi and colleagues’ illustrated experiments](https://rikiyat.github.io/blog/weight-space-programming/). Then read [Exploring Weight-Space Programming](https://arxiv.org/abs/2611.09382) for a more systematic view of what varies across tasks. Track which examples allow access to a Python environment and what feedback the editor receives.

**How would I implement a change?** Compare the original [ROME code](https://github.com/kmeng01/rome) with [MEMIT](https://github.com/kmeng01/memit). Trace how each selects layers and constructs an update. For trainable low-rank factors, start with [Microsoft’s LoRA implementation](https://github.com/microsoft/LoRA). [EasyEdit](https://github.com/zjunlp/EasyEdit) brings several editing methods under one interface. These are reference projects, separate from our runner.

**Which tests should I borrow?** Use [RippleEdits](https://aclanthology.org/2024.tacl-1.16/) to design questions whose answers should change indirectly. Use [MQuAKE](https://arxiv.org/abs/2305.14795) to ask whether an updated fact survives a chain of reasoning. Our three-letter task tests neither kind of propagation.

**Which models did we use?** See the model cards for [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) and [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B). The cards describe the base releases. Our local precision, templates and decoding settings matter when comparing numbers.

**Want to challenge this result?** Start with the [boost ledger](https://github.com/yusufcakmak/weight-space-lab/blob/main/docs/field-guide/data/paired-changes.csv). Pick a target that improved. Decide which other answers you would have protected before reading how they changed. That is the specification I want an editor to accept.

[Interactive guide](https://yusufcakmak.github.io/weight-space-lab/field-guide/) · [Download the PDF](https://yusufcakmak.github.io/weight-space-lab/field-guide/Weight-Space-Programming.pdf) · [Research archive](https://github.com/yusufcakmak/weight-space-lab) · [Yusuf Çakmak on X](https://x.com/yukocan)
