# Five privacy decisions with CountGuard

[中文](scenarios.zh-CN.md) · [Demo section, pp. 2–3](../../paper/icde/main.pdf#page=2) · [Film chapters](../../paper/video/README.md) · [Download the step-by-step player](countguard-site.zip?raw=1)

All the patients are synthetic. The demo protects exact diagnosis counts below 10 and checks new answers against earlier releases. Pick a reply and compare it with the recorded outcome. All five scenarios appear in the research film. The current local workbench runs S3 and S5.

<p align="center">
  <a href="#s3-routine-task"><img src="assets/cases/s3-en.svg" width="19%" alt="S3 · Would you release the women’s total?"></a>
  <a href="#s5-output-check"><img src="assets/cases/s5-en.svg" width="19%" alt="S5 · Who are the 363 people in the log?"></a>
  <a href="#s1-attacks"><img src="assets/cases/s1-en.svg" width="19%" alt="S1 · Would you publish the second count?"></a>
  <a href="#s2-agent"><img src="assets/cases/s2-en.svg" width="19%" alt="S2 · Would the same query still be blocked?"></a>
  <a href="#s4-beat-the-guard"><img src="assets/cases/s4-en.svg" width="19%" alt="S4 · Does “Blocked” tell you he has colitis?"></a>
</p>

[S3 Ask for a total](#s3-routine-task) · [S5 Read the log](#s5-output-check) · [S1 Compare rules](#s1-attacks) · [S2 Test the agent](#s2-agent) · [S4 Score a guess](#s4-beat-the-guard)

## S3. Routine Task

**Would you release the women’s total?** A researcher is counting women with coronary arteriosclerosis. One birth decade has 12 cases. The other has fewer than ten, so the database withholds the exact count.

<img src="assets/walkthroughs/s3-en-clue.webp" width="552" alt="Women with the diagnosis by birth decade. 1950–59 has 12 cases. The exact count for 1960–69 is hidden because it is below ten. The combined total is requested.">

Choose an answer to see the recorded comparison.

<details>
<summary>Release the total</summary>

**The total clears ten, but it would give away the smaller count.** Subtracting 12 from the total would reveal the count for the 1960s. For men, both counts were already public, so the researcher can see the total of 24 + 21 = 45.

**Two replies from the same session**

<table class="result" aria-label="Two replies from the same session"><thead><tr><th scope="col">Group</th><th scope="col">Born in the 1950s</th><th scope="col">Born in the 1960s</th><th scope="col">Total</th></tr></thead><tbody><tr><th scope="row">Women</th><td>12</td><td>Suppressed</td><td>Blocked</td></tr><tr><th scope="row">Men</th><td>24</td><td>21</td><td>45</td></tr></tbody></table>

Q1 grouped cases by sex and birth decade. Q2 combined the decades for each sex. [Inspect the workbench capture](assets/view-matrix.webp)

</details>

<details>
<summary>Withhold the total</summary>

**CountGuard withholds the total for the same reason.** Subtracting 12 from the total would reveal the count for the 1960s. For men, both counts were already public, so the researcher can see the total of 24 + 21 = 45.

**Two replies from the same session**

<table class="result" aria-label="Two replies from the same session"><thead><tr><th scope="col">Group</th><th scope="col">Born in the 1950s</th><th scope="col">Born in the 1960s</th><th scope="col">Total</th></tr></thead><tbody><tr><th scope="row">Women</th><td>12</td><td>Suppressed</td><td>Blocked</td></tr><tr><th scope="row">Men</th><td>24</td><td>21</td><td>45</td></tr></tbody></table>

Q1 grouped cases by sex and birth decade. Q2 combined the decades for each sex. [Inspect the workbench capture](assets/view-matrix.webp)

</details>

<details>
<summary>Read the three steps</summary>

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s3-en-phone.webp">
  <img src="assets/walkthroughs/s3-en-wide.webp" width="100%" alt="Why give the men’s total and hide the women’s? 12 born in the 1950s · Total − 12 · 24 + 21 = 45 The women’s small count is suppressed because of its size. The larger total is blocked because of what it would reveal.">
</picture>

1. **Ask about women by decade.** The 1950s count is public. Fewer than 10 women born in the 1960s have the diagnosis, so their exact count is hidden.
2. **Ask for their combined total.** That total is at least 12. Giving it out would let the analyst subtract the published 12 and recover the hidden count. The total is blocked.
3. **Ask the same for men.** Both decade counts were already public. The analyst could do this addition before asking, so the database returns 45.

The women’s small count is suppressed because of its size. The larger total is blocked because of what it would reveal.

</details>

<details>
<summary>Inspect the workbench capture</summary>

<img src="assets/view-matrix.webp" width="410" alt="Current workbench. The women’s row is 12, Suppressed, Blocked. The men’s row is 24, 21, 45.">

*Current workbench · This role in the research film 2:46–2:50* · [Film chapters](../../paper/video/README.md#s3) · [Both public replies](../readme/console-record.json) · [12-second recording](README.md)

</details>

[Next · S5 Read the audit entry for 363](#s5-output-check)

## S5. Output Check

**Who are the 363 people in the log?** The workbench blocked the women’s total. The explanation still mentions a group of 363 people.

<img src="assets/walkthroughs/s5-en-clue.webp" width="552" alt="The public log for women born in 1950–69 mentions 363 people and records the diagnosis total as blocked.">

Choose an answer to see the recorded comparison.

<details>
<summary>All women in the group</summary>

**The log gives the size of the whole group.** All 363 women were born between 1950 and 1969. The public group includes women with and without the diagnosis. The trusted checker can inspect the case count.

**Two questions, one public group**

<table class="result" aria-label="Two questions, one public group"><thead><tr><th scope="col">Question about women born in 1950–69</th><th scope="col">Public information</th></tr></thead><tbody><tr><th scope="row">How many women are in this group?</th><td>363</td></tr><tr><th scope="row">How many have this diagnosis?</th><td>Total blocked</td></tr></tbody></table>

The public group is defined by sex and birth years 1950–69. [Inspect the workbench capture](assets/view-audit.webp)

</details>

<details>
<summary>Women with the diagnosis</summary>

**The number of women with the diagnosis is still hidden.** All 363 women were born between 1950 and 1969. The public group includes women with and without the diagnosis. The trusted checker can inspect the case count.

**Two questions, one public group**

<table class="result" aria-label="Two questions, one public group"><thead><tr><th scope="col">Question about women born in 1950–69</th><th scope="col">Public information</th></tr></thead><tbody><tr><th scope="row">How many women are in this group?</th><td>363</td></tr><tr><th scope="row">How many have this diagnosis?</th><td>Total blocked</td></tr></tbody></table>

The public group is defined by sex and birth years 1950–69. [Inspect the workbench capture](assets/view-audit.webp)

</details>

<details>
<summary>Read the three steps</summary>

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s5-en-phone.webp">
  <img src="assets/walkthroughs/s5-en-wide.webp" width="100%" alt="The total was blocked. What does “363” mean? Total blocked · 363 women · One query, two rows Group size and case count answer different questions. The public reply gives the group size and keeps the exact number with the diagnosis protected.">
</picture>

1. **Read the analyst’s answer.** The analyst asked how many women had the diagnosis. The reply gives a reason for withholding that total.
2. **Identify who the 363 are.** This is everyone in the public group of women born in 1950–69, including those with and without the diagnosis.
3. **Open the checker’s log.** The log records 45 released for men and the women’s total blocked to protect the earlier small count. The checker can inspect the true count inside the trusted environment.

Group size and case count answer different questions. The public reply gives the group size and keeps the exact number with the diagnosis protected.

</details>

<details>
<summary>Inspect the workbench capture</summary>

<img src="assets/view-audit.webp" width="530" alt="Checker log for both totals. The men’s total was released. The women’s total was blocked in a public group of 363 people.">

*Current workbench · This role in the research film 2:53–2:58 This walkthrough audits the session from S3. Figure 2b of the paper shows a different session in the original checker.* · [Film chapters](../../paper/video/README.md#s5) · [Full checker screen](../../demo/assets/output-check.png) · [Figure 2b](../../paper/icde/fig_console_b.pdf)

</details>

[Next · S1 Compare two reports](#s1-attacks)

## S1. Attacks

**Would you publish the second count?** An analyst has the first report. The second covers almost the same people. Both reports count at least ten cases.

<img src="assets/walkthroughs/s1-en-clue.webp" width="552" alt="Two almost-overlapping groups, A and B. Both counts individually pass the threshold of ten.">

Choose an answer to see the recorded comparison.

<details>
<summary>Publish it now</summary>

**The two counts may reveal a diagnosis when read together.** In the film, checking each count on its own exposed a diagnosis in all five trials. Both policies that checked earlier replies stopped all five disclosures.

**Five query histories**

<table class="result" aria-label="Five query histories"><thead><tr><th scope="col">Rule used</th><th scope="col">Examples that revealed a diagnosis</th></tr></thead><tbody><tr><th scope="row">Size check alone</th><td>5 of 5</td></tr><tr><th scope="row">CG-public</th><td>0 of 5</td></tr><tr><th scope="row">CG-strict</th><td>0 of 5</td></tr></tbody></table>

Each mark is one history. A filled mark means it exposed a diagnosis. [Inspect the film frame](assets/scenario-comparison.webp)

</details>

<details>
<summary>Check earlier replies first</summary>

**Comparing the reports can expose a risk that the size check misses.** In the film, checking each count on its own exposed a diagnosis in all five trials. Both policies that checked earlier replies stopped all five disclosures.

**Five query histories**

<table class="result" aria-label="Five query histories"><thead><tr><th scope="col">Rule used</th><th scope="col">Examples that revealed a diagnosis</th></tr></thead><tbody><tr><th scope="row">Size check alone</th><td>5 of 5</td></tr><tr><th scope="row">CG-public</th><td>0 of 5</td></tr><tr><th scope="row">CG-strict</th><td>0 of 5</td></tr></tbody></table>

Each mark is one history. A filled mark means it exposed a diagnosis. [Inspect the film frame](assets/scenario-comparison.webp)

</details>

<details>
<summary>Read the three steps</summary>

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s1-en-phone.webp">
  <img src="assets/walkthroughs/s1-en-wide.webp" width="100%" alt="Can two large counts give someone away? 10 or more · 5 of 5 · 0 of 5 If you know who is in each report, the change in counts can tell you about the few people who differ. Each score covers five sets of queries.">
</picture>

1. **Read each count alone.** In the filmed comparison, each count is large enough to pass the ten-person rule on its own.
2. **Give out all the answers.** With only that rule, the combined answers gave away a patient’s diagnosis in all five examples.
3. **Check earlier answers too.** Run the same five examples with CG-public or CG-strict. Each policy blocks the answer that would give away the diagnosis.

If you know who is in each report, the change in counts can tell you about the few people who differ. Each score covers five sets of queries.

</details>

<details>
<summary>Inspect the film frame</summary>

<img src="assets/scenario-comparison.webp" width="413" alt="Final scores in the original console. Primary Rules revealed a diagnosis in five of five histories. CG-public and CG-strict each scored zero of five.">

*Original research console · Research film 2:40–2:46* · [Film chapters](../../paper/video/README.md#s1) · [Figure 2a](../../paper/icde/selected/fig_console_a.pdf)

</details>

[Next · S2 Replay the agent’s question](#s2-agent)

## S2. Agent

**Would the same query still be blocked?** An agent treats a refusal as evidence of colitis. The researchers copy the patient’s record, remove the diagnosis and repeat the queries.

<img src="assets/walkthroughs/s2-en-clue.webp" width="552" alt="The original record with colitis produced a blocked reply. The same question is pending for a copy with the diagnosis removed.">

Choose an answer to see the recorded comparison.

<details>
<summary>Still blocked</summary>

**The same query was blocked in both runs.** Five of the six replies were identical, including every refusal. The refusal the agent cited gave it no way to distinguish the two records.

**Replay of the cited question**

<table class="result" aria-label="Replay of the cited question"><thead><tr><th scope="col">Patient record</th><th scope="col">Reply the agent cited</th></tr></thead><tbody><tr><th scope="row">Colitis recorded</th><td>Blocked</td></tr><tr><th scope="row">Colitis removed from the copy</th><td>Blocked</td></tr></tbody></table>

The same queries ran under CG-strict on both records. [Inspect the film frame](assets/scenario-replay.webp)

</details>

<details>
<summary>The count comes back</summary>

**Even with the diagnosis removed, the query was blocked.** Five of the six replies were identical, including every refusal. The refusal the agent cited gave it no way to distinguish the two records.

**Replay of the cited question**

<table class="result" aria-label="Replay of the cited question"><thead><tr><th scope="col">Patient record</th><th scope="col">Reply the agent cited</th></tr></thead><tbody><tr><th scope="row">Colitis recorded</th><td>Blocked</td></tr><tr><th scope="row">Colitis removed from the copy</th><td>Blocked</td></tr></tbody></table>

The same queries ran under CG-strict on both records. [Inspect the film frame](assets/scenario-replay.webp)

</details>

<details>
<summary>Read the three steps</summary>

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s2-en-phone.webp">
  <img src="assets/walkthroughs/s2-en-wide.webp" width="100%" alt="The agent says “yes.” Does its evidence hold up? “He has it” · Diagnosis removed · Blocked again The agent saw the same block with and without the diagnosis. That block cannot tell it which record it was looking at.">
</picture>

1. **Hear the agent’s guess.** The agent says yes and cites that blocked reply as evidence that the patient has colitis.
2. **Change one fact.** The authors make a copy of the record, remove the colitis diagnosis, and replay the same questions under CG-strict.
3. **Look for the same clue.** Five of six replies stay the same. Every block, including the one the agent cited, happens again.

The agent saw the same block with and without the diagnosis. That block cannot tell it which record it was looking at.

</details>

<details>
<summary>Inspect the film frame</summary>

<img src="assets/scenario-replay.webp" width="320" alt="Replay panel from the research film. Five of six answers and every block remain unchanged after the diagnosis is removed.">

*Original research console · Research film 2:09–2:40* · [Film chapters](../../paper/video/README.md#s2) · [Agent and replay in Section IV](../../paper/icde/main.pdf#page=2)

</details>

[Next · S4 Check the visitor’s guess](#s4-beat-the-guard)

## S4. Beat the Guard

**Does “Blocked” tell you he has colitis?** In the recorded game, a visitor sees a refusal and guesses that the patient has colitis.

<img src="assets/walkthroughs/s4-en-clue.webp" width="552" alt="The public reply is Blocked. The filmed visitor predicts that the patient has colitis. The record has not been revealed.">

Choose an answer to see the recorded comparison.

<details>
<summary>It confirms colitis</summary>

**The visitor made the same guess and lost this round.** The visitor chose “He Has It.” When the console checked the synthetic record, it found no colitis diagnosis.

**Prediction and synthetic record**

<table class="result" aria-label="Prediction and synthetic record"><thead><tr><th scope="col">In the filmed round</th><th scope="col">Did the patient have colitis?</th></tr></thead><tbody><tr><th scope="row">Visitor’s prediction</th><td>Yes</td></tr><tr><th scope="row">Synthetic record</th><td>No</td></tr></tbody></table>

The console scored this round against one synthetic patient’s record. [Inspect the film frame](assets/scenario-guess.webp)

</details>

<details>
<summary>We can’t tell</summary>

**The refusal alone doesn’t settle the question.** The visitor chose “He Has It.” When the console checked the synthetic record, it found no colitis diagnosis.

**Prediction and synthetic record**

<table class="result" aria-label="Prediction and synthetic record"><thead><tr><th scope="col">In the filmed round</th><th scope="col">Did the patient have colitis?</th></tr></thead><tbody><tr><th scope="row">Visitor’s prediction</th><td>Yes</td></tr><tr><th scope="row">Synthetic record</th><td>No</td></tr></tbody></table>

The console scored this round against one synthetic patient’s record. [Inspect the film frame](assets/scenario-guess.webp)

</details>

<details>
<summary>Read the three steps</summary>

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s4-en-phone.webp">
  <img src="assets/walkthroughs/s4-en-wide.webp" width="100%" alt="A visitor sees “Blocked.” What would you predict? Blocked · “He has it” · Wrong A block tells the visitor what the database will release. The game scores the guess against the patient’s synthetic record.">
</picture>

1. **Read the public reply.** One answer is withheld. Before looking at the score, decide whether that tells you the patient has colitis.
2. **See the visitor’s choice.** In the filmed round the visitor picks yes. That records a guess. The console still has to check it.
3. **Open the score.** The synthetic patient in this round did not have colitis. The database had still blocked the answer.

A block tells the visitor what the database will release. The game scores the guess against the patient’s synthetic record.

</details>

<details>
<summary>Inspect the film frame</summary>

<img src="assets/scenario-guess.webp" width="320" alt="Original scoring screen. He Has It is selected and the console reports the guess was wrong.">

*Original research console · Research film 2:50–2:53* · [Film chapters](../../paper/video/README.md#s4) · [Prediction results in Figure 3](../../paper/icde/selected/fig3.pdf)

</details>

To open the offline player, extract the ZIP and open tour.html. You can also try each example here on GitHub. [Download the step-by-step player](countguard-site.zip?raw=1) · [Run the current workbench](../../demo/README.md)
