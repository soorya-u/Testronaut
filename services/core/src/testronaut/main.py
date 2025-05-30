import os
import logging
import asyncio
import aio_pika as pika
from dotenv import load_dotenv
from aio_pika.abc import AbstractIncomingMessage

from testronaut.function.queue import process_message

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

load_dotenv()


async def on_message(message: AbstractIncomingMessage):
    async with message.process():
        await process_message(message.body)


async def main():
    rabbitmq_url = os.getenv("RABBITMQ_URL")
    queue_name = os.getenv("RABBITMQ_QUEUE_NAME")
    if not rabbitmq_url or not queue_name:
        raise Exception("Environment variable is not set.")

    connection = await pika.connect_robust(url=rabbitmq_url)
    channel = await connection.channel()

    await channel.set_qos(prefetch_count=1)

    queue = await channel.declare_queue(name=queue_name, durable=True)

    log.info(f"Waiting for Messages in {queue_name}")

    await queue.consume(on_message)

    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        log.info("Shutting down process...")

    await connection.close()


if __name__ == "__main__":
    asyncio.run(main())
