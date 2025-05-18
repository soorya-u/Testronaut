from pydantic_graph import Graph
from testronaut_dependencies.app.graph.nodes import (
    GetDependencyThroughLLM,
    GetFileContent,
    GetPRDiff,
)
from testronaut_dependencies.app.graph.types import GraphState

graph = Graph(
    nodes=[GetPRDiff, GetFileContent, GetDependencyThroughLLM], state_type=GraphState
)
