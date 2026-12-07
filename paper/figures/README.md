# Manuscript figures

[Figure 1, SVG](../icde/fig_overview.svg) · [Figure 3, SVG](../icde/fig_results.svg) · [Figure 3 source rows](fig_results_source.csv)

Run these commands from the repository root with the Python environment active. The figure scripts write editable SVGs and the vector PDFs included by the manuscript.

```sh
python paper/figures/draw_overview.py
python paper/figures/draw_results.py
python src/make_paper_table.py
```

**Figure 1.** The example uses the public skeletons of two queries on the synthetic Eunomia cohort. The two displayed groups together contain the 239 people in the first public skeleton. A 1 in the matrix indicates membership. The second row is a candidate for release. The true count is visible to the trusted checker.

Two other editable layouts show the same system from different angles. [A, query pipeline](alternatives/A-query-path.svg) follows the checks in execution order. [C, message sequence](alternatives/C-message-sequence.svg) follows the messages between the four roles. Run `python paper/figures/draw_alternatives.py` to redraw them. The manuscript uses [B, public cohort membership](../icde/fig_overview.svg).

**Figure 2.** Both panels use the original vector captures of the console. In panel (a), the five Inter Display glyphs in the three footer labels have been re-embedded as a selectable OpenType font.

**Figure 3a.** Each row reports held-out balanced accuracy for ulcerative colitis and epilepsy. Point colours compare the estimate with the pre-registered 0.60 bound. Intervals are the recorded 95% bootstrap limits. The stronger search pools the two held-out halves. The open markers are the public-attributes learner from the first search; the stronger search's own comparison is in its aggregate record. [Stronger-search results](../../data/results/r24/r24_summary.csv)

**Figure 3b.** The agent used a fresh ledger in each session. The fractions are attack sessions leaving a withheld count derivable divided by the 140 attack sessions per mode. The six routine sessions per mode are excluded from those denominators. Replaying completed sessions on a single ledger is a separate measurement. [Agent results](../../data/results/r16_deepseek_agent_summary.csv) · [Ledger replay](../../data/results/r32/pooling_r16_deepseek.csv)
