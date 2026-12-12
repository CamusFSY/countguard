# The CountGuard paper

*CountGuard: Stopping LLM Agents from Combining Counts to Reveal Diagnoses.* When an analyst and an agent query the same dataset, each answer changes what the next one can disclose. The paper follows a query through the shared release ledger and measures the cost of protecting earlier answers.

[Read the four-page paper](icde/main.pdf) · [See the five demo scenarios](../docs/project/scenarios.md) · [Citation](../CITATION.cff)

[![Detail of Figure 3B enlarged from the manuscript PDF, with its location marked on page 3. The lower row counts sessions with a derivable withheld count.](../docs/project/assets/paper-detail.webp)](icde/main.pdf#page=3)

## Two counts and one diagnosis

[Figure 1](icde/main.pdf#page=2) follows two requests for men born between 1933 and 1949. The first group has 48 cases of colitis. Leaving one man out reduces that count to 47. The [repository cover](../README.md#countguard) shows the checker’s view. The agent receives 48 and then **Blocked**.

## Check a result

| Question | What the paper measures | Open the record |
| --- | --- | --- |
| What if the same queries share a history? | Across 146 sessions, 229 withheld counts matched after pooling and 0 matched on the shared replay. Exact releases fell from 508 to 227. | [Replay, p. 4](icde/main.pdf#page=4) · [Source row](../data/results/r32/pooling_r16_deepseek.csv) |
| Can earlier answers expose a withheld count? | Fresh sessions with at least one derivable count. Primary rules allowed 108/140, CG-standard and CG-strict each had 0/140. | [Figure 3B, p. 3](icde/main.pdf#page=3) · [Session CSV](../data/results/r16_deepseek_agent_summary.csv) |
| Can an analyst still get an exact answer? | In a separate workload of 50 sessions sharing one ledger, CG-strict returned 69.5% of 5,487 publishable cells exactly. | [Table I, p. 3](icde/main.pdf#page=3) · [Numeric cells](icde/selected/table1-data.csv) |
| How often did the agent predict the diagnosis correctly? | CG-strict balanced accuracy was 0.490 for colitis and 0.488 for epilepsy. The whiskers show 95% bootstrap intervals. | [Figure 3 estimates and intervals](figures/fig_results_source.csv) |
| What did checking cost? | Median added time per supported query on one million synthetic people. CG-public added 54 ms, CG-standard 60 ms and CG-strict 91 ms. | [Cost benchmark, p. 4](icde/main.pdf#page=4) |

The [executed notebook](../examples/results.ipynb) recomputes the fresh-session totals and the routine exact-return shares. The [experimental records](../data/results/README.md) index the other studies.

## Read the system design

[Figure 1, p. 2](icde/main.pdf#page=2) follows a request from SQL to its public reply. [Figure 2, p. 3](icde/main.pdf#page=3) pairs the researcher’s console with the trusted checker. You can [run those two roles locally](../demo/README.md#start-the-workbench) or [watch all five demo scenarios in the original film](video/README.md).

[Build the manuscript and its figures](figures/README.md) · [LaTeX source](icde/main.tex) · [Project overview](../README.md)
