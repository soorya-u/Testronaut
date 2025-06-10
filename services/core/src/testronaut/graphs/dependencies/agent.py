from langgraph.graph import StateGraph, START
from testronaut.graphs.dependencies.nodes import tool_nodes

builder = StateGraph()

for tool_node in tool_nodes:
    builder.add_node(tool_node.name, tool_node)

builder.add_edge(START, "get_pull_request_files")
builder.add_edge("get_pull_request_files", "extract_functions")
