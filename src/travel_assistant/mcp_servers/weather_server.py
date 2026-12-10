"""MCP server: weather via Open-Meteo (free, no API key). Run over stdio."""
import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather")
GEO = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST = "https://api.open-meteo.com/v1/forecast"


def _locate(city: str) -> dict:
    r = httpx.get(GEO, params={"name": city, "count": 1}, timeout=15)
    r.raise_for_status()
    results = r.json().get("results")
    if not results:
        raise ValueError(f"City not found: {city}")
    return results[0]


@mcp.tool()
def get_forecast(city: str, days: int = 5) -> str:
    """Current weather plus a daily forecast (1-14 days) for a city."""
    place = _locate(city)
    r = httpx.get(
        FORECAST,
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
            "forecast_days": max(1, min(days, 14)),
            "timezone": "auto",
        },
        timeout=15,
    )
    r.raise_for_status()
    data = r.json()
    cur, daily = data["current"], data["daily"]
    lines = [
        (
            f"{place['name']}, {place.get('country', '')}: now {cur['temperature_2m']}°C, "
            f"humidity {cur['relative_humidity_2m']}%, wind {cur['wind_speed_10m']} km/h"
        )
    ]
    for d, hi, lo, rain in zip(
        daily["time"], daily["temperature_2m_max"], daily["temperature_2m_min"],
        daily["precipitation_sum"], strict=True,
    ):
        lines.append(f"{d}: {lo}–{hi}°C, rain {rain} mm")
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run()
