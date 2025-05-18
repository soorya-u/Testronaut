import json
import os
import base64
from typing import Any


SMITHERY_API_KEY = os.getenv("SMITHERY_API_KEY")


def get_mcp_server(server_name: str, config: dict[str, Any]):
    config_b64 = base64.b64encode(json.dumps(config).encode())

    return f"https://server.smithery.ai//{server_name}/mcp?config={config_b64}&api_key={SMITHERY_API_KEY}"
