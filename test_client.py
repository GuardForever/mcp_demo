from __future__ import annotations

import anyio
from mcp import types
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main() -> None:
    url = 'http://127.0.0.1:8787/mcp'
    async with streamablehttp_client(url) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            init = await session.initialize()
            print('protocolVersion:', init.protocolVersion)

            tools = await session.list_tools()
            print('tools:', [t.name for t in tools.tools])

            result = await session.call_tool('health', {})
            print('health result:', result)

            weather = await session.call_tool('get_weather', {'location': 'Shanghai'})
            print('weather result:', weather)


if __name__ == '__main__':
    anyio.run(main)
