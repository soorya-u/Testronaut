from testronaut.utils.mcp import get_mcp_server, get_tools

GITHUB_MCP_SERVER_NAME = "@smithery-ai/github"


async def get_github_mcp_tools(access_token: str):
    config = _get_github_config(access_token=access_token)

    url = get_mcp_server(server_name=GITHUB_MCP_SERVER_NAME, config=config)

    return await get_tools(url=url)


def _get_github_config(access_token: str):
    return {"githubPersonalAccessToken": access_token}
