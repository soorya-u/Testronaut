from pydantic import BaseModel, HttpUrl
from typing import Optional, List, Literal


class User(BaseModel):
    login: str
    id: int
    html_url: HttpUrl


class Label(BaseModel):
    id: int
    name: str
    color: str


class PullRequest(BaseModel):
    url: HttpUrl
    id: int
    number: int
    state: Literal["open", "closed"]
    locked: bool
    title: str
    user: User
    body: Optional[str]
    created_at: str
    updated_at: str
    closed_at: Optional[str]
    merged_at: Optional[str]
    merge_commit_sha: Optional[str]
    labels: List[Label]


class Repository(BaseModel):
    id: int
    name: str
    full_name: str
    private: bool
    html_url: HttpUrl


class GitHubPullRequestWebhook(BaseModel):
    action: Literal[
        "assigned",
        "unassigned",
        "labeled",
        "unlabeled",
        "opened",
        "edited",
        "closed",
        "reopened",
        "synchronize",
        "ready_for_review",
        "locked",
        "unlocked",
        "review_requested",
        "review_request_removed",
    ]
    number: int
    pull_request: PullRequest
    repository: Repository
    sender: User
