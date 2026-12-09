# Five scenarios in the CountGuard demo

[中文导览](scenarios.zh-CN.md) · [Paper, Section V](../../paper/icde/main.pdf#page=2) · [Original film and chapter times](../../paper/video/README.md) · [Offline interactive tour (ZIP)](countguard-site.zip?raw=1)

A medical research database can reveal a diagnosis through counts alone. For instance, if the members of a small group are known, reporting that everyone in it has a condition reveals each person’s diagnosis. This demo protects the exact number when fewer than **10 people in a group have the diagnosis**. The gateway also checks whether a new answer would give away a count it withheld earlier. All the patients are synthetic.

Start with [S3, the routine analysis](#s3-routine-task), to see why two answers to an ordinary research question can receive different decisions. All five scenarios appear in the research film. You can also run S3 and S5 in the [current local workbench](../../demo/README.md).

[S1 Compare policies](#s1-attacks) · [S2 Test the agent’s evidence](#s2-agent) · [S3 Read the counts](#s3-routine-task) · [S4 Judge a prediction](#s4-beat-the-guard) · [S5 Inspect the decision](#s5-output-check)

## S1. Attacks

**Can individually publishable counts reveal a diagnosis together?** The research console replays five prepared query histories under three policies. Read the final scores below. Checking the size of each count alone allowed a diagnosis to be inferred in **5 of 5 histories**. CG-public and CG-strict checked combinations of answers and blocked the revealing release in all five.

<img src="assets/scenario-comparison.webp" width="413" alt="Original policy headings and final scores. A diagnosis was revealed in 5 of 5 histories under Primary Rules, 0 of 5 under CG-public and 0 of 5 under CG-strict.">

*Research-console recording, 2:40–2:46. The headings and final scores come from the same screen.* [Paper Figure 2a](../../paper/icde/selected/fig_console_a.pdf)

## S2. Agent

**Does a blocked reply support the agent’s “yes”?** A recorded agent claims that a synthetic patient has colitis and cites a blocked reply. The authors remove the diagnosis from a copy of that patient’s record and replay the same queries under CG-strict. What would you expect to change if the block really were evidence for the diagnosis?

<details>
<summary>See what changed in the replay</summary>

Five of the six replies stayed the same, including **every block**. The particular block the agent cited occurred with either diagnosis status. A confident answer and the evidence for it can be checked separately.

<img src="assets/scenario-replay.webp" width="320" alt="Recorded replay panel. Five of six answers are unchanged. Every block stays the same after the diagnosis is removed.">

</details>

*Research-console recording, 2:09–2:40. The replay with the diagnosis removed begins at 2:29.*

## S3. Routine Task

**Why suppress a small count and then block a larger total?** An analyst asks how many patients with coronary arteriosclerosis were born in the 1950s and 1960s. Read the women’s row from left to right.

| Public reply | What determined it |
| --- | --- |
| **12 released** for the 1950s | The count passes the checks and the analyst receives the exact number. |
| **Suppressed** for the 1960s | Fewer than 10 women born in that decade have the diagnosis. Giving an exact number would disclose a small group’s case count. |
| **Blocked** for both decades combined | This total is already at least 12. Giving it would let the analyst subtract the published 12 and recover the suppressed count. |

<img src="assets/view-matrix.webp" width="410" alt="Current workbench. The women’s row reads 12, Suppressed, Blocked. The men’s row reads 24, 21, 45.">

The same rules apply to the men’s row. Both **24** and **21** were already public, so returning **45** reveals nothing new about the two decade counts. [Two recorded public replies](../readme/console-record.json) · [12-second workbench recording](README.md)

*Research film, 2:46–2:50. The matrix above is from the current workbench.*

## S4. Beat the Guard

**Would you trust a guess made from the public replies?** Here the visitor takes the agent’s role. The research console accepts a prediction, then checks it against the synthetic record. In the filmed round, the visitor selected **He Has It**.

<details>
<summary>Reveal the score for this round</summary>

The console marked the guess **wrong**. The visitor saw a block even though the synthetic patient did not have colitis. One round illustrates how the game scores a guess. The paper evaluates prediction accuracy across many sessions in Figure 3.

<img src="assets/scenario-guess.webp" width="320" alt="Original guess panel with He Has It selected. The console scores this guess wrong.">

</details>

*Research-console recording, 2:50–2:53.* [Prediction results in Figure 3](../../paper/icde/selected/fig3.pdf)

## S5. Output Check

**How can a trusted reviewer verify the decision?** Follow S3’s second query into the checker. The log records one decision per result. The men’s total was released exactly. The women’s total was blocked because it would reveal a suppressed cell. The **363** in the logged reason counts everyone in the public group, across diagnosis statuses.

<img src="assets/view-audit.webp" width="530" alt="Current checker excerpt. Men, released exactly. Women, blocked because the answer would reveal a suppressed cell in a public group of 363 people.">

The checker can inspect the underlying count inside the trusted environment. The analyst receives only the public reply. The current workbench hides the underlying counts until the checker explicitly opens them. [Full checker screen](../../demo/assets/output-check.png) · [Checker example in Figure 2b](../../paper/icde/fig_console_b.pdf)

*Research film, 2:53–2:58. The log excerpt above is from the current workbench.*

To use the [offline tour](countguard-site.zip?raw=1), extract the ZIP, open `index.html`, and select **Five demo scenarios**. The five recorded screens are included.
