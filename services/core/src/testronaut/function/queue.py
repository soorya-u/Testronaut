import json
import logging

from testronaut.models.pull_request import PullRequestPayload

log = logging.getLogger(__name__)

async def process_message(body: bytes):
    data = json.loads(body)

    payload = PullRequestPayload(**data)

    log.info(f"[✓] Processing message: {data}")
    log.info("[✓] Done processing\n")
