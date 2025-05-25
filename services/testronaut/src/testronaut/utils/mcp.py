import json
import os
import base64
from typing import Any
import mcp
from mcp.client.streamable_http import streamablehttp_client
from langchain_mcp_adapters.tools import load_mcp_tools


SMITHERY_API_KEY = os.getenv("SMITHERY_API_KEY")


def get_mcp_server(server_name: str, config: dict[str, Any]):
    config_b64 = base64.b64encode(json.dumps(config).encode())

    return f"https://server.smithery.ai/{server_name}/mcp?config={config_b64}&api_key={SMITHERY_API_KEY}"


async def get_tools(url: str):
    async with streamablehttp_client(url) as (read_stream, write_stream, _):
        async with mcp.ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            tools = await load_mcp_tools(session=session)

            return tools
