# Experimental records

The agent study counts **sessions**. Table I measures **cells**. Use the row that matches the claim you want to check.

| Published result | How to recover it |
| --- | --- |
| 108/140 under primary rules, 0/140 each under CG-standard and CG-strict | In the [fresh-session summary](r16_deepseek_agent_summary.csv), sum `sessions_supp_new` across diagnoses within a policy. Sum `n` for the denominator. |
| 69.5% of publishable cells returned exactly under CG-strict | In [Table I](../../paper/icde/selected/table1-data.csv), read `exact_share` for `D4FSDRT-LG-strict+range+totals`. This workload has 50 sessions sharing a ledger and 5,487 publishable cells. |
| Median checking overhead of 54, 60 and 91 ms | The [Cost paragraph on p. 4](../../paper/icde/main.pdf#page=4) reports the medians for 281 supported queries on one million synthetic people. |

[Read the paper](../../paper/README.md) · [Recompute the first two results](../../examples/results.ipynb)

## Study inventory

These CSVs contain measurements on synthetic data. Study labels such as `r16` identify the original runs. Configuration names beginning with `LG` or containing `-LG-` use the gateway's research name. The paper uses CG-public, CG-standard and CG-strict.

| To check | Start here |
| --- | --- |
| Numeric cells, policies and exact-answer rates in Table I | [Table I data](../../paper/icde/selected/table1-data.csv) · [Generator with source-column mappings](../../src/make_paper_table.py) |
| Figure 3A point estimates and 95% bootstrap limits | [Plotted values](../../paper/figures/fig_results_source.csv) · [Stronger-search summary](r24/r24_summary.csv) |
| Figure 3B balanced accuracy and sessions with a derivable withheld count | [Fresh-session agent results](r16_deepseek_agent_summary.csv) |
| Pooling independent releases versus replaying the same queries on one ledger | [Replay comparison](r32/pooling_r16_deepseek.csv) |
| Agent choosing new queries on one shared ledger | [Agent estimates](r32/shared_agent_summary.csv) · [Final ledger audit](r32/shared_ledger_audit.csv) |
| Effects of workload order and public strata on exact returns | [Original summaries](r32/strata_summary.csv) · [Confirmation runs](r33/strata_confirm_summary.csv) |

In the agent summaries, `uc` denotes ulcerative colitis, `n` counts sessions, and `ci_lo` and `ci_hi` bound the confidence interval for balanced accuracy. For Figure 3B, sum `sessions_supp_new` across the two diagnoses to recover the numerator printed under each policy. A session can contribute at most one to that numerator.

## Read the ledger replay

[![In the fixed replay, recoveries fell from 229 to zero and exact releases from 508 to 227.](../../docs/project/assets/ledger-comparison.svg)](r32/pooling_r16_deepseek.csv)

The [replay CSV](r32/pooling_r16_deepseek.csv) has one row for 2,135 queries from 146 sessions. The `per_session_pooled_` columns combine answers already released in separate sessions. The `one_ledger_` columns replay those same queries in order against one shared, seeded ledger. Both use CG-strict.

| Suffix | What it counts | Separate | Shared |
| --- | --- | ---: | ---: |
| `released` | Exact releases | 508 | 227 |
| `withheld_derivable` | Withheld counts with an inferred value | 245 | 1 |
| `withheld_derivable_value_matched` | Inferred values equal to the recorded count | 229 | 0 |

The one inference in the shared replay disagreed with the record. Zero refers to exact matches in this replay. The [adaptive study](r32/shared_agent_summary.csv) lets the agent choose its next query. Figure 3B [counts sessions](r16_deepseek_agent_summary.csv), so its denominator is different.

The input cohort is kept separately from these results. The [fetch script](../fetch_eunomia.py) verifies the pinned [Eunomia GiBleed archive](https://github.com/OHDSI/EunomiaDatasets/tree/3d349dcdd79cc346b8e36eb837e49feffe7f7497) and extracts the three tables used by the console.
