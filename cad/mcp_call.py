"""Gọi AutoCAD MCP server (autocad-mcp, engine ezdxf) qua stdio — cùng cấu hình với .omp/mcp.json.

Dùng:  python cad/mcp_call.py <tool> '<json args>'     (in kết quả JSON)
       hoặc import `session()` để gọi nhiều tool trong một phiên.
"""
import asyncio
import json
import os
import sys
from contextlib import asynccontextmanager

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = json.load(open(os.path.join(ROOT, ".omp", "mcp.json")))["mcpServers"]["autocad"]


@asynccontextmanager
async def session():
    transport = StdioTransport(command=CONFIG["command"], args=CONFIG.get("args", []),
                               env={**os.environ, **CONFIG.get("env", {})}, cwd=ROOT)
    async with Client(transport, timeout=CONFIG.get("timeout", 120000) / 1000) as client:
        async def call(tool, **args):
            res = await client.call_tool("call_tool", {"name": tool, "arguments": args}, raise_on_error=False)
            data = res.structured_content if res.structured_content is not None else [c.text for c in res.content if hasattr(c, "text")]
            if isinstance(data, dict) and set(data) == {"result"}:
                data = data["result"]
            return data
        yield client, call


async def _main(tool, args):
    async with session() as (client, call):
        if tool in ("search_tools", "describe_tool"):
            res = await client.call_tool(tool, args, raise_on_error=False)
            out = res.structured_content or [c.text for c in res.content if hasattr(c, "text")]
        else:
            out = await call(tool, **args)
        print(json.dumps(out, ensure_ascii=False, indent=1)[:60000])


if __name__ == "__main__":
    asyncio.run(_main(sys.argv[1], json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}))
