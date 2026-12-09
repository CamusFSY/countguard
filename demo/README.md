# Local console and MCP server

The public console lets an analyst run the paper's routine task and a trusted output checker inspect the decisions. Install the dependencies and synthetic data using the [quick start](../README.md#run-the-console).

![The running CountGuard console. The strict policy releases the men's total of 45 and blocks the women's total after an earlier breakdown.](assets/routine-task.png)

The [annotated figure](../README.md#a-decision-in-the-console) links the blocked row in this screenshot to the two relevant entries in the same session’s log. In **Routine task**, run the default diagnosis by sex and birth decade, then by sex alone. **Released** returns an exact count. **Suppressed** withholds a small cell. **Blocked** means a ledger check stopped the release. In **Output check**, the session log includes the underlying synthetic counts and the rule for each decision.

## Connect an MCP client

Configure a stdio server with the absolute path to `.venv/bin/python` as its command and the absolute path to `demo/mcp_server.py` as its single argument. The two tools are `describe_schema`, which describes the supported aggregate grammar, and `run_aggregate_sql`, which returns released counts and decision statuses. The Python package uses its research name, `lineageguard`.

The console and MCP server default to `lg-strict` (CG-strict) and use the ledger for `eunomia-gibleed-5.3`. Clients querying the same frozen dataset should share its ledger, policy and state directory. `LG_PROJECT` identifies the dataset version and `LG_STATE_DIR` sets the state directory. The default is `~/.lineageguard/projects`. The checker interface binds to loopback. Its audit log contains true counts and belongs inside the trusted environment.

## Check the gateway

With the quick-start environment active, run these commands from the repository root.

~~~sh
python -m pytest -q
PYTHONPATH=src python tests/test_groups.py
PYTHONPATH=src python tests/test_combinations.py
PYTHONPATH=src python tests/test_derived.py
~~~

The tests cover the range check and two MCP clients sharing a dataset ledger. The three standalone checks compare ledger decisions with exact-rational or exhaustive calculations on small instances.
