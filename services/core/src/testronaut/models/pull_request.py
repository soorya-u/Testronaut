from pydantic import BaseModel


class PullRequestPayload(BaseModel):
    installationId: int
    ownerName: str
    repositoryName: str
    prNumber: int
