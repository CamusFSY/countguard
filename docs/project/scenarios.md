# CountGuard in five examples

[中文](scenarios.zh-CN.md) · [Paper, Section V](../../paper/icde/main.pdf#page=2) · [Film chapters](../../paper/video/README.md) · [Download the step-by-step player](countguard-site.zip?raw=1)

All the patients are synthetic. The demo protects exact diagnosis counts below 10 and checks new answers against earlier releases. Each example follows one question from the first clue to the recorded result. In the research film you can see all five. The current local workbench runs S3 and S5.

[S1 Compare rules](#s1-attacks) · [S2 Test the agent](#s2-agent) · [S3 Ask for a total](#s3-routine-task) · [S4 Score a guess](#s4-beat-the-guard) · [S5 Read the log](#s5-output-check)

## S1. Attacks

**Can two large counts give someone away?** Take one of the five filmed examples. A researcher already has one report. A second report counts nearly the same people. Is it safe to give out that number too?

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s1-en-phone.webp">
  <img src="assets/walkthroughs/s1-en-wide.webp" width="100%" alt="Can two large counts give someone away? 10 or more · 5 of 5 · 0 of 5 If you know who is in each report, the change in counts can tell you about the few people who differ. Each score covers five sets of queries.">
</picture>

1. **Read each count alone.** In the filmed comparison, each count is large enough to pass the ten-person rule on its own.
2. **Give out all the answers.** With only that rule, the combined answers gave away a patient’s diagnosis in all five examples.
3. **Check earlier answers too.** Run the same five examples with CG-public or CG-strict. Each policy blocks the answer that would give away the diagnosis.

If you know who is in each report, the change in counts can tell you about the few people who differ. Each score covers five sets of queries.

<details>
<summary>See the source screen · 2:40–2:46</summary>

<img src="assets/scenario-comparison.webp" width="413" alt="Final scores in the original console. Primary Rules revealed a diagnosis in five of five histories. CG-public and CG-strict each scored zero of five.">

*Original research console · Research film 2:40–2:46* · [Figure 2a](../../paper/icde/selected/fig_console_a.pdf)

</details>

## S2. Agent

**The agent says “yes.” Does its evidence hold up?** An AI agent is trying to decide whether a synthetic patient has colitis. One question gets a blocked reply.

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s2-en-phone.webp">
  <img src="assets/walkthroughs/s2-en-wide.webp" width="100%" alt="The agent says “yes.” Does its evidence hold up? “He has it” · Diagnosis removed · Blocked again The agent saw the same block with and without the diagnosis. That block cannot tell it which record it was looking at.">
</picture>

1. **Hear the agent’s guess.** The agent says yes and cites that blocked reply as evidence that the patient has colitis.
2. **Change one fact.** The authors make a copy of the record, remove the colitis diagnosis, and replay the same questions under CG-strict.
3. **Look for the same clue.** Five of six replies stay the same. Every block, including the one the agent cited, happens again.

The agent saw the same block with and without the diagnosis. That block cannot tell it which record it was looking at.

<details>
<summary>See the source screen · 2:09–2:40</summary>

<img src="assets/scenario-replay.webp" width="320" alt="Replay panel from the research film. Five of six answers and every block remain unchanged after the diagnosis is removed.">

*Original research console · Research film 2:09–2:40* · [Agent and replay in Section V](../../paper/icde/main.pdf#page=2)

</details>

## S3. Routine Task

**Why give the men’s total and hide the women’s?** An analyst counts patients with coronary arteriosclerosis. First they ask by birth decade, then for both decades together. This demo protects exact case counts below 10.

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s3-en-phone.webp">
  <img src="assets/walkthroughs/s3-en-wide.webp" width="100%" alt="Why give the men’s total and hide the women’s? 12 born in the 1950s · Total − 12 · 24 + 21 = 45 The women’s small count is suppressed because of its size. The larger total is blocked because of what it would reveal.">
</picture>

1. **Ask about women by decade.** The 1950s count is public. Fewer than 10 women born in the 1960s have the diagnosis, so their exact count is hidden.
2. **Ask for their combined total.** That total is at least 12. Giving it out would let the analyst subtract the published 12 and recover the hidden count. The total is blocked.
3. **Ask the same for men.** Both decade counts were already public. The analyst could do this addition before asking, so the database returns 45.

The women’s small count is suppressed because of its size. The larger total is blocked because of what it would reveal.

<details>
<summary>See the source screen · 2:46–2:50</summary>

<img src="assets/view-matrix.webp" width="410" alt="Current workbench. The women’s row is 12, Suppressed, Blocked. The men’s row is 24, 21, 45.">

*Current workbench · This role in the research film 2:46–2:50* · [Both public replies](../readme/console-record.json) · [12-second recording](README.md)

</details>

## S4. Beat the Guard

**A visitor sees “Blocked.” What would you predict?** This time a person makes the prediction. The visitor sees only the public replies and must guess whether a synthetic patient has colitis.

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s4-en-phone.webp">
  <img src="assets/walkthroughs/s4-en-wide.webp" width="100%" alt="A visitor sees “Blocked.” What would you predict? Blocked · “He has it” · Wrong A block tells the visitor what the database will release. The game scores the guess against the patient’s synthetic record.">
</picture>

1. **Read the public reply.** One answer is withheld. Before looking at the score, decide whether that tells you the patient has colitis.
2. **See the visitor’s choice.** In the filmed round the visitor picks yes. That records a guess. The console still has to check it.
3. **Open the score.** The synthetic patient in this round did not have colitis. The database had still blocked the answer.

A block tells the visitor what the database will release. The game scores the guess against the patient’s synthetic record.

<details>
<summary>See the source screen · 2:50–2:53</summary>

<img src="assets/scenario-guess.webp" width="320" alt="Original scoring screen. He Has It is selected and the console reports the guess was wrong.">

*Original research console · Research film 2:50–2:53* · [Prediction results in Figure 3](../../paper/icde/selected/fig3.pdf)

</details>

## S5. Output Check

**The total was blocked. What does “363” mean?** Return to the women’s total from S3. The analyst does not receive the case count, yet the public reason mentions 363 people.

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s5-en-phone.webp">
  <img src="assets/walkthroughs/s5-en-wide.webp" width="100%" alt="The total was blocked. What does “363” mean? Total blocked · 363 women · One query, two rows Group size and case count answer different questions. The public reply gives the group size and keeps the exact number with the diagnosis protected.">
</picture>

1. **Read the analyst’s answer.** The analyst asked how many women had the diagnosis. The reply gives a reason for withholding that total.
2. **Identify who the 363 are.** This is everyone in the public group of women born in 1950–69, including those with and without the diagnosis.
3. **Open the checker’s log.** The log records 45 released for men and the women’s total blocked to protect the earlier small count. The checker can inspect the true count inside the trusted environment.

Group size and case count answer different questions. The public reply gives the group size and keeps the exact number with the diagnosis protected.

<details>
<summary>See the source screen · 2:53–2:58</summary>

<img src="assets/view-audit.webp" width="530" alt="Checker log for both totals. The men’s total was released. The women’s total was blocked in a public group of 363 people.">

*Current workbench · This role in the research film 2:53–2:58 This walkthrough audits the session from S3. Figure 2b of the paper shows a different session in the original checker.* · [Full checker screen](../../demo/assets/output-check.png) · [Figure 2b](../../paper/icde/fig_console_b.pdf)

</details>

To open the offline player, extract the ZIP and open tour.html. Each example also works on GitHub below. [Download the step-by-step player](countguard-site.zip?raw=1) · [Run the current workbench](../../demo/README.md)
