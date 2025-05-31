import json
import logging

log = logging.getLogger(__name__)

async def process_message(body):
    data = json.loads(body)
    log.info(f"[✓] Processing message: {data}")
    log.info("[✓] Done processing\n")
