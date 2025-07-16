import logging
from queue import Queue
from dotenv import load_dotenv
import grpc
import asyncio

from testro_tensor.queue.consumer import EmbeddingConsumer
from testro_tensor.database import DBClient
from testro_tensor.service import TensorService
from testro_tensor.generated import add_service_to_server, Chunk

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

load_dotenv()


async def serve():
    await DBClient.verify_connection()

    queue: Queue[Chunk] = Queue()

    consumer_thread = EmbeddingConsumer(queue=queue)
    consumer_thread.start()

    server = grpc.aio.server()
    add_service_to_server(TensorService(queue=queue), server)

    # TODO: Need to make it secure in prod
    server.add_insecure_port("[::]:6000")
    await server.start()

    log.info("Async gRPC server started on port 6000")
    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve())
