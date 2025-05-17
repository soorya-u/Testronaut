from typing import Optional
from fastapi import APIRouter, Header, Request, status

from testronaut_core.app.models.events import GitHubPullRequestWebhook

webhook_router = APIRouter(prefix="/webhook")

@webhook_router.post("/", status_code=status.HTTP_204_NO_CONTENT)
async def handle_webhook(
    request: Request, x_github_event: Optional[str] = Header(None)
):
    if x_github_event != "pull_request":
        return None

    body = await request.json()
    payload = GitHubPullRequestWebhook(**body)

    pr = payload.pull_request
    print(f"PR #{pr.number} '{pr.title}' {payload.action} by {payload.sender.login}")

    return {"status": "pull_request received"}
