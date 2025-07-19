import logging
import grpc
import asyncio

from testro_tensor.queue.consumer import ChunkConsumer
from testro_tensor.services.grpc import TensorService
from testro_tensor.container.provider import Container
from testro_tensor.generated import add_service_to_server

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


async def serve():
    container = Container()
    database_service = container.database_service()
    await database_service.verify_collection()

    container.wire(
        modules=["testro_tensor.services.grpc", "testro_tensor.queue.consumer"]
    )

    consumer_thread = ChunkConsumer()
    consumer_thread.start()

    server = grpc.aio.server()
    add_service_to_server(TensorService(), server)

    # TODO: Need to make it secure in prod
    port = container.config.PORT or 6000
    server.add_insecure_port(f"[::]:{port}")
    await server.start()

    log.info(f"Async gRPC server started on port {port}")
    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve())
