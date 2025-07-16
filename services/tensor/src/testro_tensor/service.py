from queue import Queue
from typing import override
from grpc.aio import ServicerContext
from typing import AsyncIterator
from google.protobuf.empty_pb2 import Empty

from testro_tensor.database import DBClient
from testro_tensor.generated import (
    TensorServicer,
    Chunk,
    ChunkBatch,
    ChunkRequest,
    Metadata,
)
from testro_tensor.embeddings import CodeTransformer


class TensorService(TensorServicer):
    def __init__(self, queue: Queue[Chunk]) -> None:
        super().__init__()
        self.queue = queue
        self.transformer = CodeTransformer()
        self.db = DBClient()

    @override
    async def UpsertChunks(
        self, request_iterator: AsyncIterator[Chunk], context: ServicerContext
    ) -> Empty:
        async for request in request_iterator:
            self.queue.put(request)

        return Empty()

    @override
    async def GetSimilarChunks(
        self, request: ChunkRequest, context: ServicerContext
    ) -> ChunkBatch:
        embedding = self.transformer.get_embeddings([request.chunk.content])
        # TODO: Search by Owner Name and Repo Name
        points = await self.db.search_chunks(embedding, request.similar_chunk_count)

        chunks: list[Chunk] = []

        chunks = [
            Chunk(content=point["content"], metadata=Metadata(*point))
            for point in points
        ]

        return ChunkBatch(chunks=chunks)
