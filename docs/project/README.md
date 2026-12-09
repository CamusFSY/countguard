# CountGuard walkthrough

Why can the console return 45 for men and withhold the total for women? This 12-second recording follows two requests against the synthetic Eunomia cohort.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="../../demo/assets/routine-task.png">
  <img src="assets/walkthrough.gif" width="960" alt="The console runs a breakdown by sex and birth decade, requests the totals, then inspects the blocked women’s total.">
</picture>

[Original MP4](../../demo/assets/console-walkthrough.mp4?raw=1) · [Paper](../../paper/icde/main.pdf) · [Run the console](../../README.md#run-the-console)

For women, the first reply gives 12 for those born in the 1950s and withholds the 1960s count. If the second reply gave a total, subtracting 12 would reveal that missing count. CountGuard blocks the women’s total and returns 45 for men, whose counts of 24 and 21 are already public. [The two queries explained](../../README.md#two-questions-about-the-same-patients) · [Both recorded replies](../readme/console-record.json)

## The two recorded queries

Read each row from the earlier decade counts to the requested total. The last column explains the decision on desktop. On a phone, the reason sits directly below its group.

<picture>
  <source media="(max-width: 640px)" srcset="../readme/decision-decades-mobile.svg">
  <img src="../readme/decision-decades.svg" width="100%" alt="The first request returns men’s decade counts of 24 and 21. The women’s first count is 12 and the second is suppressed.">
</picture>

<picture>
  <source media="(max-width: 640px)" srcset="../readme/decision-totals-mobile.svg">
  <img src="../readme/decision-totals.svg" width="100%" alt="The second request returns 45 for men and a blocked status for women.">
</picture>

## The workbench in three views

These browser captures follow the same two requests. Select an image to see the original pixels.

**Release matrix.** The line connects the selected total to its two birth-decade cells.

[![A line joins the two decade cells to the selected women’s total. The total is marked Blocked.](assets/view-matrix.webp)](assets/view-matrix.webp)

**Selected cell.** The researcher can read why the result was withheld.

[![Cell detail for women born in 1950–69. The explanation says the total would reveal a withheld decade count.](assets/view-cell.webp)](assets/view-cell.webp)

**Checker log.** Request Q2 has two decisions. The checker can read both rules with underlying counts hidden.

[![The masked audit table contains Group, Decision and Rule. One row is released exactly and the other is blocked.](assets/view-audit.webp)](assets/view-audit.webp)

[Phone screenshot](../../demo/assets/routine-task-mobile.png) · [Original five-scenario research film](../../paper/video/README.md) · [Project page and sharing materials](homepage-entry.md)
