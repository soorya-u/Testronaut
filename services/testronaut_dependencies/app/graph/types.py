from dataclasses import dataclass, field
from github import Github


@dataclass
class GraphState:
    stack: set[str] = field(default_factory=set)
    results: dict[str, str] = field(default_factory=dict)


@dataclass
class GraphDeps:
    gh: Github
    owner_name: str
    repo_name: str
    pr_number: int
    commit_sha: str
