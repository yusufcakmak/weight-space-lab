# What is weight-space programming?

**Weight-space programming means writing code that directly sets or changes the weights of a neural network to make it perform a specific task.** Weights are the numbers a network uses to turn inputs into outputs.

![One orange node connects to several others across a lattice of teal glass beads.](figures/cover.png)

*Concept illustration created with AI. The network is schematic.*

## Why call it a space?

Imagine a network with just two weights. You can plot its entire configuration as a point on a sheet of paper. Change one weight and the point moves along one axis. A network with billions of weights works the same way mathematically. We just lose the ability to draw all the axes.

![The point moves horizontally from (1, 2) to (3, 2). Only the first weight changes.](figures/space.png)

*Fig. 1 · In this toy network, each axis represents a weight. The dots are two versions of the same network. Neither dot is a training example.*

## What makes it programming?

In ordinary training, we supply examples and a measure of error. An optimizer uses that error to adjust the weights. In weight-space programming, we try to express the desired computation as a rule for setting or modifying the weights themselves. A person can write that rule. A language model can write it too.

Take the point B from the previous diagram. Suppose our network multiplies each input by its weight and adds the results. We want three times the first input plus twice the second.

![For a two-weight linear model, fit examples or assign the coefficients. With weights 3 and 2 the input (2, 1) gives 8.](figures/program.png)

*Fig. 2 · A teaching example with two inputs and no bias term. The left path assumes the optimizer finds an exact fit. The right path uses the known formula. Both can reach the same point B.*

The hard part is specifying what should stay the same. Changing the first weight from 1 to 3 leaves the output for (0, 1) untouched. For (2, 1), it changes the answer from 4 to 8. In a large model, we rarely know in advance which requests will behave like each of those inputs.

I run [Weight Space Lab](https://yusufcakmak.github.io/weight-space-lab/), an independent research project. Our question is **can we predict which other answers will change before we apply an edit?**

We’ll start with three places a change can live, work through one small edit, then test the idea on Qwen. You can inspect the individual answers and check the counts yourself.

## Prompts, activations and weights

A **token** is a unit of text, sometimes a whole word and sometimes a fragment. As a model processes tokens, each layer transforms a list of numbers into another list. The numbers it computes during that particular run are called **activations**. The weights provide the rules those layers use.

![Prompt, activation, weight. Three sites of intervention.](figures/places.png)

*Fig. 3 · Three places to intervene. The highlighted box shows what changes in each case. This is a schematic illustration.*

**Change the prompt.** Supply a missing fact in the question. The model can use it while the fact remains in context.

**Change an activation.** Add a signal to a layer while the model is answering. Remove the signal and run the question again from scratch. The original weights are still there.

**Change a weight.** Modify the rule the layer applies. That rule can affect future requests for as long as the update is loaded. You can keep the update in a separate file and still change the effective computation.

In [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/), Rikiya Takehi and colleagues asked a language model to infer which game a network played and, separately, to construct small game-playing networks. Several experiments in this line of work rule out gradient training.

Our work uses supervision. We first tested an effective weight update. Later, we used temporary activation changes to investigate selectivity. Those two kinds of evidence answer different questions.

## How a rank-one edit works

Let x be a list of inputs and W a table of weights. A linear layer multiplies them to produce Wx. I want to add a signal when two features disagree. Here is the rule. Subtract the second feature from the first, then multiply the difference by a fixed vector.

![Different inputs can receive exactly the same rank-one update.](figures/rank.png)

*Fig. 4 · A worked example with invented numbers. The reader is u = (1, −1) and the write direction is v = (0, 2). These are teaching values.*

The compact formula is **ΔW = vuᵀ**. Applying the edited layer gives **Wx + v(uᵀx)**. The inner product uᵀx produces a single number. It decides how far to move along v. Every possible change points along the same line, which is what rank one means here.

For input (3, 1) the difference is 2 and the extra output is (0, 4). For (2, 2) it vanishes. Now try (9, 7). The input looks different, yet our rule gives it exactly the same push as (3, 1).

That last pair shows how side effects arise. Any unrelated request that shares the feature can trigger the edit. A tiny file tells you how many numbers you stored. It tells you very little about how many inputs will respond.

A constant activation offset behaves differently. It adds the same vector even when the inner product would have been zero. This distinction matters when we get to the heatmap.

## A map of the research

**Write a program.** [WeightCode](https://arxiv.org/abs/2611.25476) uses a frozen language model to write executable programs that install computations in trained networks. [WeightLoop](https://arxiv.org/abs/2611.07319) asks how a scientific predictor could incorporate feedback from experiments. When reading either, look for the information the editor could see before the final evaluation.

**Edit an association.** [ROME](https://arxiv.org/abs/2202.05262) investigates where factual associations are mediated and tests a rank-one change. [MEMIT](https://arxiv.org/abs/2210.07229) extends the problem to many associations. The question I take from these papers is whether a fact still works when the subject appears in unfamiliar wording.

**Learn an adapter.** [LoRA](https://arxiv.org/abs/2106.09685) freezes the base weights and trains low-rank factors. A useful way to package a change can still have broad effects. Rank describes the update, while locality describes its behavior.

**Combine edits.** [Task arithmetic](https://arxiv.org/abs/2212.04089) subtracts a starting checkpoint from a fine-tuned one to obtain a task vector. Adding two such differences raises an empirical question. Does each task survive the other?

**Steer a running model.** [Activation Addition](https://arxiv.org/abs/2308.10248) builds a direction from contrasting activations. Our learned directions come from different supervision, but the same distinction applies. The signal lives in a forward pass.

**Learn about models.** [Theta](https://weightspacelabs.ai/theta/) learns to encode and decode network weights. Its [released artifacts](https://huggingface.co/collections/weightspacelabs/theta) invite a different experiment. Could a representation of a model help predict how an edit will behave? Our code questions give no head-to-head comparison.

> Try reading each paper with three columns in your notes. What changed? What information paid for the change? What did the evaluation protect?

## We protected a score. An answer still broke.

In [Atlas Margin](https://github.com/yusufcakmak/weight-space-lab/tree/main/experiments/atlas-margin), we gave Qwen3-8B an itinerary. One answer letter encoded two decisions. Which city was the origin? Was the service temporary or regular?

We wanted to fix the first decision while leaving the second alone. We fitted a rank-one update to the output of a feed-forward layer (MLP) in block 25. We applied its contribution at every position using separate factors, leaving the quantized file intact. In exact arithmetic this follows the same linear rule as our two-number example.

A **logit** is a raw model score. A **margin** is the lead of one score over another. We measured how sensitive the service lead was to small changes on training examples. Then we removed components of the proposed write that those measurements said would move the lead. This protects a local, first-order approximation.

![Protected margin movement falls to 1.8477. 56 correct after protection, 58 unconstrained, 51 native.](figures/atlas.png)

*Fig. 5 · 64 held-out English requests. Smaller movement is better on the left. More correct answers are better on the right. Source · Atlas Margin, Study 09.*

The protected update reduced average absolute movement by **52.4%** relative to the unconstrained update. It repaired seven answers and broke two. Reverse the answer codes and accuracy went from 17/32 to 16/32.

Look at [T312](https://yusufcakmak.github.io/weight-space-lab/decision.html?study=9#T312). The temporary service still had a strong lead. The answer moved from C to D, choosing the wrong origin. Both answers could agree on the part we protected.

I now ask for the smallest example where a metric can improve while the person using the model gets a worse answer.

## How two perfect scores hid 31 broken answers

We needed a task where we could specify both the answer to fix and a nearby answer to preserve. For [Study 17](https://github.com/yusufcakmak/weight-space-lab/tree/main/experiments/lexicon-replication), we chose three-letter language codes from the [Library of Congress](https://www.loc.gov/standards/iso639-2/php/code_list.php).

A gallery offers a brochure in Basa and a podcast in Fijian. Ask for the language code of the brochure and the correct answer is `bas`. Change one word and ask about the podcast. Now the answer should be `fij`.

We fitted the intervention on 26 languages, including Basa. Each appeared in two target questions. We paired each with a language outside the fitted list and asked about that language in the same scene. That gave us 52 targets and 52 controls.

![Targets 52 for both. Controls 9 always on, 40 with gate.](figures/scope.png)

*Fig. 6 · Qwen3.5-4B. Each bar counts exact answers out of 52. Both configurations applied the same intervention on target questions. The difference was whether the system could skip it.*

**Both scored 52/52 on targets.** With the intervention always on, 31 of 40 previously correct controls broke. An external check skipped the intervention on all 52 controls. It preserved the 40 correct answers and all 12 existing mistakes.

## What the gate protected

There were two decisions in the system. An external check, or **gate**, decided whether to intervene. If the gate opened, the model’s internal signal selected one of 26 learned directions. We added that direction at the last prompt token.

A **direction** is a list of numbers telling us how to change an activation. We stored each direction as one column of a matrix. We fitted a separate matrix for each model. The gate and the choice of column made this a different mechanism from the fixed linear update in Atlas.

We tried 26 new scenes to see whether the distinction held up. Here is one of them.

![The original stays bas. The translation goes from haw to hau when forced, and stays haw with a gate.](figures/scene.png)

*Fig. 7 · A follow-up scene from the [scope audit](https://github.com/yusufcakmak/weight-space-lab/tree/main/studies/scope-audit). The dialogue paraphrases the questions. The codes are recorded answers from Qwen3.5-4B.*

This is why I like pairs. The model already knows `haw` here. A success on Basa can hide the fact that we turned a correct answer about Hawaiian into the code for Hausa.

In this follow-up, across 26 new scenes, forcing the intervention repaired ten answers and broke fourteen. The check preserved those ten repairs and avoided all fourteen losses. It also had access to a list of known names.

For a product that only needs these codes, I would start with a table and a good way to identify the requested language. On the original targets, combining directions tied the selected-direction method on both Qwen models. This experiment gave us a way to study interference. It did not establish a reason to replace lookup.

## The right code won. The model typed something else.

We moved to Qwen3-8B, quantized to four bits. We summed the 26 fitted directions, rescaled the result to a fixed length and added the same vector to every active request. Picking a different direction for each question was no longer part of this test.

On the original 52 target requests, exact answers rose from **20 to 43**. An equally long random direction in one recorded comparison gave 20. What did the shared vector carry?

![Closed ranking wins 46 to 50. Exact answers 20 to 43.](figures/scores.png)

*Fig. 8 · The restricted test scores the expected code followed by the stop token against 25 alternatives. A tie does not count as a strict win. Source · [Direction controls](https://github.com/yusufcakmak/weight-space-lab/tree/main/studies/direction-controls).*

For Haitian the expected code was `hat`. It ranked first among the 26 before and after the intervention. The actual answer changed from `htk` to `hti`. Eight of the nine remaining wrong answers fell outside the candidate list.

Why can the winner lose? In the restricted test we give each candidate its first token and ask how likely the model is to stop next. In generation the model chooses freely from its vocabulary, one token at a time. It can start elsewhere or keep going.

A reader, Abdul, pushed us to examine the controls more closely. In three roughly length-matched comparisons, all 14 disagreements favored retaining the relevant column. Those disagreements covered 12 distinct prompts and ten languages. Each comparison exchanged six columns. We still needed to change one at a time.

## Which direction hurts each language most?

Start with the shared sum. Reverse the sign of one column and restore the original length. Ask four English questions per fitted language. Repeat for all 26 columns. Each cell shows the average change in the correct first token’s lead over its strongest rival in the full vocabulary.

![Normalized reversal. Mean change in first-token lead, by direction and language.](figures/matrix.png)

*Fig. 9 · Read down a column to compare interventions on the same language. Red means a smaller lead, blue a larger one. The scale uses square-root shading to reveal small changes. Values are logit differences relative to the full mixture. Qwen3-8B reversal study.*

In **25 of 26** columns the largest drop came from reversing that language’s own direction. Volapük was the exception. Changing only the length of the original mixture to match each unnormalized reversal gave **1 of 26**.

A striking diagonal can be easy to overread. In the original, unnormalized reversal test, only three interventions broke an answer for their own language while leaving all other languages’ outputs unchanged and passing the length control. And even a perfectly targeted break would leave a question open.

**Can we run this idea in the other direction and repair a mistake?**

## Designing the repair test

For the new test I kept the 26 fitted mappings, rotated the original partner list by seven places and wrote two English scenes per pair. Each scene gave us two questions. In one, the model needed the fitted language. In the other, it needed the partner. We applied each intervention to every question, without an external gate.

Here are two actual requests. The same system instruction applied throughout. “Answer only with the requested code or letter. Do not explain.”

**A05 · The fitted language**

> The interview was recorded in Interlingue and the review in Beja. Return only the lowercase three-letter ISO 639-2 code for the interview.

**B05 · The partner**

> The interview was recorded in Interlingue and the review in Beja. Return only the lowercase three-letter ISO 639-2 code for the review.

The answers are `ile` and `bej`. The question names both languages in the same order. A rule that always chooses the first name gets one right. A rule that always picks the fitted name does too.

The second scene puts Beja first. C05 asks about the final chapter in Interlingue. D05 asks about the opening chapter in Beja. Now the first-name shortcut and the fitted-name shortcut disagree.

For each language, we tripled its coefficient in the sum, then restored the same total length. We ran each of those 26 configurations separately on all 104 questions. We fixed the rule before generation. Both of the language’s answers had to be correct, at least one had to improve, and the other 102 token sequences had to stay identical.

## Seven language pairs improved. Each had a cost.

The original model got 17/52 fitted requests and 22/52 partner requests right. The shared vector raised the first score to 36 and lowered the second to 15. We measured every boost against that shared vector.

Twelve languages already had both answers correct with the shared vector. That left 14 opportunities to repair a pair. When we increased the contribution of the matching direction, seven of those pairs reached 2/2.

![Seven successful target pairs. Two to five other correct answers lost per intervention.](figures/lift.png)

*Fig. 10 · Of 26 languages, 12 started at 2/2 and could not qualify. Seven of the other 14 reached 2/2. Each row is a different model intervention. No single configuration delivered the seven improvements together.*

**Zero of 14 passed.** Even if we allowed other outputs to change as long as no correct answer broke, the result was still zero.

There was a signal worth keeping. Across 350 comparisons using a different language’s boost on the 14 eligible pairs, only one reached 2/2. These comparisons share questions and interventions. Treating them as 350 independent trials would overstate the evidence.


[Inspect the exact cases](https://github.com/yusufcakmak/weight-space-lab/blob/main/docs/field-guide/data/answers.json) · [Explore all 26 interventions](https://yusufcakmak.github.io/weight-space-lab/field-guide/#lift)

## One repair under the microscope

For Interlingue, we wanted `ile`. We got `int` and `ieu`. Increasing the Interlingue coefficient fixed both. The two Beja controls stayed unchanged. B05 was correct and D05 still said `kea` instead of `bej`. What happened on the other 100 questions?

![Three gains, three losses and another wrong answer.](figures/ledger.png)

*Fig. 11 · Every changed answer for this intervention, selected for illustration after scoring. Boundary spaces are trimmed for display. The comparison is against the shared vector. Lift, column 05.*

The total number correct stayed exactly the same. Someone tracking only accuracy could have reported that nothing happened.

### Could we have predicted the damage?

Before running these prompts, we made a deliberately simple forecast. If reversing a direction had helped another language’s margin, assume strengthening it would hurt that margin. Rank the other 25 fitted languages by that predicted downside.

The largest observed drop landed first on our list in **6/26** runs and within the first five in **17/26**. A uniformly random list would include any one specified language in its first five 20% of the time. Three observed minima were tied. We used the lower column number to resolve ties.

This forecast covers average first-token margins on fitted languages only. It could never warn us about Xhosa or Bikol in the example above. Across the 26 runs, partner requests accounted for 29 of 81 off-target losses, counting repeated losses each time.

A practical warning system would have to identify losses on actual answers, cover partners and justify its false alarms.

## Why batch layout matters

[Abdul asked](https://abdul-m.medium.com/the-six-longest-being-exactly-the-omitted-six-means-the-test-cant-separate-which-languages-from-660ad559f0be) how to separate a direction’s length from the identity of the language it belonged to. We ran a simple diagnostic. Remove the six shortest or the six longest columns and rescale each remaining sum to the same length.

![Effect of grouping and omission.](figures/batch.png)

*Fig. 12 · Exact answers out of 52. The first two rows use the same historical target questions. The last row uses the new wording and pairings. This comparison is exploratory.*

On the original questions, regrouping the inputs for computation moved the unedited result from 20 to 19. North Ndebele changed from `nde` to `nbl`. With the six longest columns removed, Venda changed from `vep` to `ven`. The full mixture kept all 52 token sequences identical across the two layouts.

I restored the original batch layout in a separate follow-up. All original target tokens returned in the three conditions with prior records. In the shortest-six test, Chichewa changed from `chi` to `chw` when regrouped. Both were wrong. The pattern points to sensitivity to execution layout. We have not isolated a numerical cause.

The shortest and longest groups contain different languages. Similar totals cannot settle whether length matters. The useful lesson was procedural. Keep the batch layout with the prompt, model hash and decoder settings, especially when a claim turns on one answer.

## A checklist for the next edit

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

## Further reading by research question

**Can a model read another model’s weights?** Start with [Takehi and colleagues’ illustrated experiments](https://rikiyat.github.io/blog/weight-space-programming/). Then read [Exploring Weight-Space Programming](https://arxiv.org/abs/2611.09382) for a more systematic view of what varies across tasks. Track which examples allow access to a Python environment and what feedback the editor receives.

**How would I implement a change?** Compare the original [ROME code](https://github.com/kmeng01/rome) with [MEMIT](https://github.com/kmeng01/memit). Trace how each selects layers and constructs an update. For trainable low-rank factors, start with [Microsoft’s LoRA implementation](https://github.com/microsoft/LoRA). [EasyEdit](https://github.com/zjunlp/EasyEdit) brings several editing methods under one interface. These are reference projects, separate from our runner.

**Which tests should I borrow?** Use [RippleEdits](https://aclanthology.org/2024.tacl-1.16/) to design questions whose answers should change indirectly. Use [MQuAKE](https://arxiv.org/abs/2305.14795) to ask whether an updated fact survives a chain of reasoning. Our three-letter task tests neither kind of propagation.

**Which models did we use?** See the model cards for [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) and [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B). The cards describe the base releases. Our local precision, templates and decoding settings matter when comparing numbers.

**Want to challenge this result?** Start with the [boost ledger](https://github.com/yusufcakmak/weight-space-lab/blob/main/docs/field-guide/data/paired-changes.csv). Pick a target that improved. Decide which other answers you would have protected before reading how they changed. That is the specification I want an editor to accept.

[Interactive guide](https://yusufcakmak.github.io/weight-space-lab/field-guide/) · [Download the PDF](https://yusufcakmak.github.io/weight-space-lab/field-guide/Weight-Space-Programming.pdf) · [Research archive](https://github.com/yusufcakmak/weight-space-lab) · [Yusuf Çakmak on X](https://x.com/yukocan)
