# CountGuard walkthrough

Why can the console return 45 for men and withhold the total for women? This 12-second recording follows two requests against the synthetic Eunomia cohort.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="../../demo/assets/routine-task.png">
  <img src="assets/walkthrough.gif" width="960" alt="The console runs a breakdown by sex and birth decade, requests the totals, then inspects the blocked women’s total.">
</picture>

[Original MP4](../../demo/assets/console-walkthrough.mp4?raw=1) · [Paper](../../paper/icde/main.pdf) · [Run the console](../../README.md#run-the-console)

The first request releases 24 and 21 for men. Their total of 45 reveals nothing beyond those two counts. For women, the first request withholds the 1960s count. The second request consults that same release history and withholds the total. The public response records a status for the withheld cells. [Inspect both responses](../readme/console-record.json)

[Phone screenshot](../../demo/assets/routine-task-mobile.png) · [Original five-scenario research film](../../paper/video/README.md) · [Project page and sharing materials](homepage-entry.md)
