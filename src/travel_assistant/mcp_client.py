"""MCP client: launches our three servers as stdio subprocesses and exposes tools by name."""
import sys
from functools import lru_cache

from langchain_mcp_adapters.client import MultiServerMCPClient

_PKG = "travel_assistant.mcp_servers"


def _stdio(module: str) -> dict:
    return {"transport": "stdio", "command": sys.executable, "args": ["-m", f"{_PKG}.{module}"]}


@lru_cache
def get_client() -> MultiServerMCPClient:
    return MultiServerMCPClient(
        {
            "weather": _stdio("weather_server"),
            "flights": _stdio("flights_server"),
            "hotels": _stdio("hotels_server"),
        }
    )


_tools: dict | None = None


async def _get_tools() -> dict:
    """Load tool definitions once per process (each load spawns the server subprocesses)."""
    global _tools
    if _tools is None:
        _tools = {t.name: t for t in await get_client().get_tools()}
    return _tools


async def call_tool(name: str, **kwargs) -> str:
    """Call one MCP tool by name and return its text output."""
    tools = await _get_tools()
    if name not in tools:
        raise KeyError(f"MCP tool not found: {name}")
    result = await tools[name].ainvoke(kwargs)
    if isinstance(result, list):  # content blocks -> plain text
        return "\n".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in result)
    return str(result)
