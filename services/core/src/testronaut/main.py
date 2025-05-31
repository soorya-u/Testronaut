import os
import logging
import asyncio
import signal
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
        raise Exception(
            f"Environment variable is not set: {'RABBITMQ_URL' if rabbitmq_url is None else ''} {'RABBITMQ_QUEUE_NAME' if queue_name is None else ''}"
        )

    connection = await pika.connect_robust(url=rabbitmq_url)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)

    queue = await channel.declare_queue(name=queue_name, durable=True)

    log.info(f"Waiting for Messages in queue: {queue_name}")
    await queue.consume(on_message)

    stop_event = asyncio.Event()

    def shutdown():
        log.info("Shutting down process...")
        stop_event.set()

    loop = asyncio.get_running_loop()
    loop.add_signal_handler(signal.SIGINT, shutdown)
    loop.add_signal_handler(signal.SIGTERM, shutdown)

    try:
        await stop_event.wait()
    finally:
        log.info("Shutting down...")
        await connection.close()


if __name__ == "__main__":
    asyncio.run(main())
