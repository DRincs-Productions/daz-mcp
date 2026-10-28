"""Exercise the real stdio MCP process and live DAZ read endpoint."""
import asyncio
import json
from pathlib import Path
from fastmcp import Client
from fastmcp.client.transports import StdioTransport


async def main():
    root = Path(__file__).resolve().parents[1]
    transport = StdioTransport(command=str(root / '.venv/Scripts/drincs-daz-mcp.exe'), args=[])
    async with Client(transport) as client:
        tools = await client.list_tools()
        result = await client.call_tool('scene_inventory', {'limit': 5})
        assert not result.is_error
        print(json.dumps({'tools': [tool.name for tool in tools],
                          'inventory': result.data}))


asyncio.run(main())
