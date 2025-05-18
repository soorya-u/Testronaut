import os
import mcp
from mcp.client.streamable_http import streamablehttp_client

REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_USERNAME = os.getenv("REDIS_USERNAME")
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")

REDIS_MCP_SERVER_NAME = "@redis/mcp-redis"


def get_redis_config():
    return {
        "redisPwd": REDIS_PASSWORD,
        "redisSSL": False,
        "redisHost": REDIS_HOST,
        "redisPort": REDIS_PORT,
        "redisUsername": REDIS_USERNAME,
        "redisCAPath": "",
        "redisCACerts": "",
        "redisCertReqs": "required",
        "redisSSLKeyfile": "",
        "redisSSLCertfile": "",
    }


async def get_redis_tools(url: str):
    async with streamablehttp_client(url) as (read_stream, write_stream, _):
        async with mcp.ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            print(f"Available tools: {', '.join([t.name for t in tools_result.tools])}")
