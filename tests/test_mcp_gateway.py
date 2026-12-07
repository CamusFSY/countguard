"""Exercise the public stdio entry point and its dataset-bound, cross-session ledger."""
import asyncio
import json
import os
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = Path(__file__).resolve().parents[1] / 'demo/mcp_server.py'


async def count_people(state):
    env = {**os.environ, 'LG_STATE_DIR': str(state), 'LG_PROJECT': 'smoke-eunomia-5.3', 'LG_MODE': 'lg-strict'}
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env=env)
    async with stdio_client(params) as (reader, writer), ClientSession(reader, writer) as client:
        await client.initialize()
        assert {t.name for t in (await client.list_tools()).tools} == {'describe_schema', 'run_aggregate_sql'}
        result = await client.call_tool('run_aggregate_sql', {'sql': 'SELECT COUNT(DISTINCT p.person_id) AS n FROM person p'})
        rows = json.loads(result.content[0].text)['rows']
        assert rows == [{'group': [], 'status': 'released', 'count': 2694}]


def test_two_clients_share_the_dataset_ledger(tmp_path):
    asyncio.run(count_people(tmp_path))
    asyncio.run(count_people(tmp_path))
    records = [json.loads(line) for line in (tmp_path / 'smoke-eunomia-5.3/log.jsonl').read_text().splitlines()]
    assert len({record['session'] for record in records}) == 2
