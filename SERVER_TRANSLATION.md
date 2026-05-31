# server.py 中文速读

## 作用
这个文件启动一个 HTTP MCP 服务，提供两个工具给 Dify：
- `health`：检查服务是否可用
- `get_weather(location)`：查某个城市的当前天气

## 代码翻译（精简）

```python
import os
from datetime import datetime
from urllib.parse import quote
import httpx
from mcp.server.fastmcp import FastMCP

# 读取环境变量，没有就用默认值
HOST = os.getenv("MCP_HOST", "0.0.0.0")
PORT = int(os.getenv("MCP_PORT", "8787"))
MOUNT_PATH = os.getenv("MCP_PATH", "/mcp")

# 创建 MCP 服务
mcp = FastMCP(
    name="local-weather-mcp",
    instructions="给 Dify 本地测试用的天气工具",
    host=HOST,
    port=PORT,
    streamable_http_path=MOUNT_PATH,  # MCP HTTP 路径
)

# 工具1：健康检查
@mcp.tool()
def health():
    return {
        "ok": True,
        "service": "local-weather-mcp",
        "now": datetime.now().isoformat(timespec="seconds"),
    }

# 工具2：按城市查天气
@mcp.tool()
def get_weather(location: str):
    if not location or not location.strip():
        return "location is required, for example: Shanghai"

    # 处理城市名，避免 URL 特殊字符问题
    safe_location = quote(location.strip())
    url = f"https://wttr.in/{safe_location}?format=j1"

    # 请求天气接口
    try:
        resp = httpx.get(url, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        return f"天气查询失败: {e}"

    # 解析需要的字段并拼接成文本
    current = (data.get("current_condition") or [{}])[0]
    nearest = (data.get("nearest_area") or [{}])[0]
    area_name = (nearest.get("areaName", [{}])[0].get("value")) or location.strip()
    temp_c = current.get("temp_C", "?")
    feels_like = current.get("FeelsLikeC", "?")
    humidity = current.get("humidity", "?")
    wind_kmph = current.get("windspeedKmph", "?")
    weather_desc = (current.get("weatherDesc", [{}])[0].get("value")) or "?"
    observed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return (
        f"{area_name} weather now: {weather_desc}; temperature {temp_c}C; "
        f"feels like {feels_like}C; humidity {humidity}%; wind {wind_kmph} km/h. "
        f"observed_at(local): {observed_at}"
    )

# 启动服务（HTTP MCP）
if __name__ == "__main__":
    mcp.run(transport="streamable-http")
```
