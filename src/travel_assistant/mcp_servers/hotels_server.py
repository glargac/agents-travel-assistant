"""MCP server: hotel web search via DuckDuckGo (no API key). Run over stdio."""
from ddgs import DDGS
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("hotels")


@mcp.tool()
def search_hotels(destination: str, preferences: str = "", max_results: int = 6) -> str:
    """Search the web for hotels in a destination; returns title, snippet and URL per result."""
    query = f"best hotels in {destination} {preferences}".strip()
    results = DDGS().text(query, max_results=max_results)
    if not results:
        return "No results."
    return "\n\n".join(f"{r['title']}\n{r['body']}\n{r['href']}" for r in results)


if __name__ == "__main__":
    mcp.run()
