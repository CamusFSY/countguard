# Local console and MCP server

Use the [quick start](../README.md#run-the-console) to install the dependencies and synthetic Eunomia data. The public workbench runs **Routine task** and **Output check**. The **Recordings** tab includes a walkthrough of this build and the original five-scenario research film.

The [five-scenario guide](../docs/project/scenarios.md) pairs each research scenario with a recorded screen and explains which decisions appear in this workbench. [中文导览](../docs/project/scenarios.zh-CN.md)

![The live CountGuard result matrix, with women’s total selected after two routine requests.](assets/routine-task.png)

1. With a fresh ledger, leave **Coronary arteriosclerosis** selected. **Run breakdown** returns counts by sex and birth decade. **Run totals** asks for counts by sex across both decades.
2. Select a cell. When both requests have run, the line connects the two birth decades with the total for the selected sex. **Cell detail** shows the decision. The request history lets you return to the matrix as it stood after an earlier request for that diagnosis.
3. **Inspect request** opens the corresponding entry in **Output check**. Expand **Executed SQL** to read the query. **Show underlying counts** is an explicit action in the trusted checker. Returning to the researcher view clears the checker display.

[Current walkthrough](assets/console-walkthrough.mp4?raw=1) · [Phone screenshot](assets/routine-task-mobile.png) · [Output checker](assets/output-check.png) · [Original S3 screen](../video/public/ui4/u2.jpg) · [Original research film](../paper/video/README.md)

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
