import asyncio
import os
import mcp
from mcp.client.streamable_http import streamablehttp_client
from langchain_mcp_adapters.tools import load_mcp_tools


async def get_testromcp_tools():
    url = os.getenv("TESTROMCP_URL") or ""
    async with streamablehttp_client(url) as (read_stream, write_stream, _):
        async with mcp.ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            tools = await load_mcp_tools(session=session)

            return tools

testromcp_tools = asyncio.run(get_testromcp_tools())