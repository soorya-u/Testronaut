import json


async def process_message(body):
    data = json.loads(body)
    print(f"[✓] Processing message: {data}")
    print("[✓] Done processing\n")
