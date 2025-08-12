import logging
from asyncio import Queue
from typing import AsyncIterator, override
from grpc.aio import ServicerContext
from google.protobuf.empty_pb2 import Empty
from dependency_injector.wiring import inject, Provide

from testro_tensor.services.database import DatabaseService
from testro_tensor.generated import (
    TensorServicer,
    Chunk,
    ChunkBatch,
    ChunkRequest,
    Metadata,
)
from testro_tensor.services.embeddings import EmbeddingService

log = logging.getLogger(__name__)


class TensorService(TensorServicer):
    @inject
    def __init__(
        self,
        queue: Queue[Chunk] = Provide["work_queue"],
        transformer: EmbeddingService = Provide["embedding_service"],
        db: DatabaseService = Provide["database_service"],
    ) -> None:
        super().__init__()
        self.queue = queue
        self.transformer = transformer
        self.db = db

    @override
    async def UpsertChunks(
        self, request_iterator: AsyncIterator[Chunk], context: ServicerContext
    ) -> Empty:
        log.debug("recieved upsert request")

        async for request in request_iterator:
            log.debug(f"snippet request recieved: {request.metadata.name}")
            await self.queue.put(request)

        log.debug("completed upsert request")

        return Empty()

    @override
    async def GetSimilarChunks(
        self, request: ChunkRequest, context: ServicerContext
    ) -> ChunkBatch:
        embedding = await self.transformer.get_embeddings([request.chunk.content])
        # TODO: Search by Owner Name and Repo Name
        points = await self.db.search_chunks(embedding, request.similar_chunk_count)

        chunks: list[Chunk] = []

        chunks = [
            Chunk(content=point["content"], metadata=Metadata(**point))
            for point in points
        ]

        return ChunkBatch(chunks=chunks)
