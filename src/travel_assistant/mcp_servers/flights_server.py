"""MCP server: airport lookup from the offline `airportsdata` dataset. Run over stdio."""
import airportsdata
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("flights")
_AIRPORTS = airportsdata.load("IATA")  # dict keyed by IATA code


@mcp.tool()
def find_airports(city: str, limit: int = 5) -> str:
    """Find airports whose city name matches (case-insensitive), with IATA codes."""
    needle = city.strip().lower()
    hits = [a for a in _AIRPORTS.values() if needle and needle in a["city"].lower()]
    if not hits:
        return f"No airports found for '{city}'."
    return "\n".join(
        f"{a['iata']} - {a['name']} ({a['city']}, {a['country']})" for a in hits[:limit]
    )


if __name__ == "__main__":
    mcp.run()
