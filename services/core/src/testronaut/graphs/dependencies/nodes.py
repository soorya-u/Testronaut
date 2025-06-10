from testronaut.tools.mcp.testromcp import testromcp_tools
from langgraph.prebuilt import ToolNode

tool_nodes = [ToolNode([tool]) for tool in testromcp_tools]