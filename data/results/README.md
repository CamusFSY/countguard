# Experimental records

These CSVs contain measurements on synthetic data. Study labels such as `r16` identify the original runs. Configuration names beginning with `LG` or containing `-LG-` use the gateway's research name. The paper uses CG-public, CG-standard and CG-strict.

The [executed results notebook](../../examples/results.ipynb) combines the two diagnosis groups in the fresh-session study and checks the three routine exact-return shares against Table I.

| To check | Start here |
| --- | --- |
| Numeric cells, policies and exact-answer rates in Table I | [Table I data](../../paper/icde/selected/table1-data.csv) · [Generator with source-column mappings](../../src/make_paper_table.py) |
| Figure 3A point estimates and 95% bootstrap limits | [Plotted values](../../paper/figures/fig_results_source.csv) · [Stronger-search summary](r24/r24_summary.csv) |
| Figure 3B balanced accuracy and sessions with a derivable withheld count | [Fresh-session agent results](r16_deepseek_agent_summary.csv) |
| Pooling independent releases versus replaying the same queries on one ledger | [Replay comparison](r32/pooling_r16_deepseek.csv) |
| Agent choosing new queries on one shared ledger | [Agent estimates](r32/shared_agent_summary.csv) · [Final ledger audit](r32/shared_ledger_audit.csv) |
| Effects of workload order and public strata on exact returns | [Original summaries](r32/strata_summary.csv) · [Confirmation runs](r33/strata_confirm_summary.csv) |

In the agent summaries, `uc` denotes ulcerative colitis, `n` counts sessions, and `ci_lo` and `ci_hi` bound the confidence interval for balanced accuracy. For Figure 3B, sum `sessions_supp_new` across the two diagnoses to recover the numerator printed under each policy. A session can contribute at most one to that numerator.

The input cohort is kept separately from these results. The [fetch script](../fetch_eunomia.py) verifies the pinned [Eunomia GiBleed archive](https://github.com/OHDSI/EunomiaDatasets/tree/3d349dcdd79cc346b8e36eb837e49feffe7f7497) and extracts the three tables used by the console.
