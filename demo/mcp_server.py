"""MCP gateway for the synthetic Eunomia dataset. See the repository README."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from mcp.server.fastmcp import FastMCP  # noqa: E402

from lineageguard.data import load_eunomia  # noqa: E402
from lineageguard.gateway import GatewaySession, SCHEMA_TEXT  # noqa: E402

MODE = os.environ.get("LG_MODE", "lg-strict")
SESSION = GatewaySession(load_eunomia(), mode=MODE, project=os.environ.get("LG_PROJECT") or "eunomia-gibleed-5.3")

server = FastMCP(name="countguard",
                   instructions="Aggregate-only access to a synthetic OMOP health database behind CountGuard "
                                "disclosure control. Call describe_schema first, then run_aggregate_sql.")


@server.tool(description="Describe the tables, the accepted query shape and the meaning of cell statuses.")
def describe_schema() -> str:
    return SCHEMA_TEXT + f"\nActive disclosure-control mode: {SESSION.label.replace('LineageGuard', 'CountGuard')}."


@server.tool(description="Run one aggregate SQL query (COUNT(DISTINCT p.person_id) AS n) through the disclosure-control "
                         "gateway. Every output cell is released, suppressed or blocked (with a reason).")
def run_aggregate_sql(sql: str) -> str:
    return json.dumps(SESSION.query(sql))


if __name__ == "__main__":
    server.run("stdio")
