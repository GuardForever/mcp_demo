from __future__ import annotations

import os
from datetime import datetime
from typing import Any
from urllib.parse import quote

import httpx
from mcp.server.fastmcp import FastMCP

HOST = os.getenv('MCP_HOST', '0.0.0.0')
PORT = int(os.getenv('MCP_PORT', '8787'))
MOUNT_PATH = os.getenv('MCP_PATH', '/mcp')

mcp = FastMCP(
    name='local-weather-mcp',
    instructions='Weather tools for local Dify testing.',
    host=HOST,
    port=PORT,
    streamable_http_path=MOUNT_PATH,
)


@mcp.tool(description='Return a health check payload so you can verify MCP connectivity from Dify.')
def health() -> dict[str, Any]:
    return {
        'ok': True,
        'service': 'local-weather-mcp',
        'now': datetime.now().isoformat(timespec='seconds'),
    }


@mcp.tool(description='Get current weather by city name using wttr.in. Example location: Shanghai, Beijing, Tokyo.')
def get_weather(location: str) -> str:
    if not location or not location.strip():
        return 'location is required, for example: Shanghai'

    safe_location = quote(location.strip())
    url = f'https://wttr.in/{safe_location}?format=j1'

    try:
        resp = httpx.get(url, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        return f'天气查询失败: {e}'

    current = (data.get('current_condition') or [{}])[0]
    nearest = (data.get('nearest_area') or [{}])[0]

    area_name = location.strip()
    try:
        area_name = nearest.get('areaName', [{}])[0].get('value') or area_name
    except Exception:
        pass

    temp_c = current.get('temp_C', '?')
    feels_like = current.get('FeelsLikeC', '?')
    humidity = current.get('humidity', '?')
    wind_kmph = current.get('windspeedKmph', '?')

    weather_desc = '?'
    try:
        weather_desc = current.get('weatherDesc', [{}])[0].get('value') or '?'
    except Exception:
        pass

    observed_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    return (
        f"{area_name} weather now: {weather_desc}; temperature {temp_c}C; feels like {feels_like}C; "
        f"humidity {humidity}%; wind {wind_kmph} km/h. observed_at(local): {observed_at}"
    )


if __name__ == '__main__':
    mcp.run(transport='streamable-http')
