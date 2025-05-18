import mcp
from mcp.client.streamable_http import streamablehttp_client

GITHUB_MCP_SERVER_NAME = "@smithery-ai/github"


def get_github_config(access_token: str):
    return {"githubPersonalAccessToken": access_token}


async def get_tool(url: str, tool_name: str):
    async with streamablehttp_client(url) as (read_stream, write_stream, _):
        async with mcp.ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            tools_result = await session.list_tools()
            tool = next((t for t in tools_result.tools if t.name == tool_name), None)

            if tool is None:
                raise ValueError(f"Tool '{tool_name}' not found in MCP server")

            return session, tool
