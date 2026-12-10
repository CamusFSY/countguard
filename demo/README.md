# Run the CountGuard workbench

Submit two requests as the analyst, then open the second one as the trusted checker. On the synthetic cohort, the men’s total is **45** and the women’s total is **Blocked**. The same decisions appear in the [12-second recording](../docs/project/README.md).

## Start the workbench

Use Python 3.12 on Linux or macOS. Run the following in a terminal. Setup downloads and verifies the synthetic Eunomia data. The last command starts a fresh ledger for this example.

~~~sh
git clone https://github.com/CamusFSY/countguard.git
cd countguard
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python data/fetch_eunomia.py
LG_MODE=lg-strict LG_STATE_DIR="$(mktemp -d)" python demo/web/server.py
~~~

Open [the local workbench](http://127.0.0.1:8600). After setup, the two roles and both recordings work offline.

| Action | What you should see |
| --- | --- |
| Leave **Coronary arteriosclerosis** selected and choose **Run breakdown**. | Q1 splits both groups by birth decade. Men have 24 and 21 cases. Women have 12 and one count below 10, shown as **Suppressed**. |
| Choose **Run totals**. | Q2 returns **45** for men. For women, subtracting 12 from an exact total would reveal the suppressed count, so the total is **Blocked**. |
| Select the women’s total, then **Inspect request**. | The trusted checker opens Q2. The two rows show the rule behind each decision. Underlying counts are hidden until the checker explicitly reveals them. |

![The live CountGuard workbench after Q2. The selected women’s total connects to its two birth-decade cells.](assets/routine-task.png)

Use the request history to revisit either matrix. In **Output check**, expand **Executed SQL** to see the query. The [original research film](../paper/video/README.md) covers all five scenarios. In the workbench, choose **Recordings** to play the short walkthrough or jump to a chapter of the research film.

[Illustrated cases](../docs/project/scenarios.md) · [中文导览](../docs/project/scenarios.zh-CN.md) · [Output checker screenshot](assets/output-check.png) · [Phone screenshot](assets/routine-task-mobile.png)

## Connect an MCP client

Configure a stdio server with the absolute path to `.venv/bin/python` as its command and the absolute path to `demo/mcp_server.py` as its single argument. The two tools are `describe_schema`, which describes the supported aggregate grammar, and `run_aggregate_sql`, which returns released counts and decision statuses. The Python package uses its research name, `lineageguard`.

For a persistent ledger, start the server with `python demo/web/server.py`. The console and MCP server default to `lg-strict` (CG-strict) and use the ledger for `eunomia-gibleed-5.3`. Clients querying the same frozen dataset should share its ledger, policy and state directory. `LG_PROJECT` identifies the dataset version and `LG_STATE_DIR` sets the state directory. The default is `~/.lineageguard/projects`. The checker interface binds to loopback. Its audit log contains true counts and belongs inside the trusted environment.

## Check the gateway

With the quick-start environment active, run these commands from the repository root.

~~~sh
python -m pytest -q
PYTHONPATH=src python tests/test_groups.py
PYTHONPATH=src python tests/test_combinations.py
PYTHONPATH=src python tests/test_derived.py
~~~

The tests cover the range check and two MCP clients sharing a dataset ledger. The three standalone checks compare ledger decisions with exact-rational or exhaustive calculations on small instances.
