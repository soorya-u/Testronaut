import asyncio
from queue import Queue
import queue
import threading
from typing import override
from uuid import uuid4
from qdrant_client.http.models import PointStruct
from dependency_injector.wiring import inject, Provide

from testro_tensor.services.embeddings import EmbeddingService

from testro_tensor.services.database import DatabaseService
from testro_tensor.generated import Chunk


class ChunkConsumer(threading.Thread):
    @inject
    def __init__(
        self,
        batch_size: int = Provide["config.BATCH_SIZE"],
        queue_timeout_seconds: int = Provide["config.QUEUE_TIMEOUT_SECONDS"],
        queue: Queue[Chunk] = Provide["work_queue"],
        transformer: EmbeddingService = Provide["embedding_service"],
        db: DatabaseService = Provide["database_service"],
    ) -> None:
        super().__init__()
        self.daemon = True
        self.queue = queue
        self.transformer = transformer
        self.db = db
        self.batch_size = batch_size
        self.queue_timeout_seconds = queue_timeout_seconds

    @override
    def run(self) -> None:
        batch: list[Chunk] = []
        while True:
            try:
                item = self.queue.get(timeout=self.queue_timeout_seconds)

                batch.append(item)

                if len(batch) < self.batch_size:
                    continue

                asyncio.run(self._process_batch(batch=batch))

            except queue.Empty:
                if batch:
                    asyncio.run(self._process_batch(batch=batch))

    async def _process_batch(self, batch: list[Chunk]):
        contents = [b.content for b in batch]
        embeddings = self.transformer.get_embeddings(contents)
        metadatas = [b.metadata for b in batch]
        points: list[PointStruct] = []

        for content, embedding, metadata in zip(contents, embeddings, metadatas):
            point = self.db.get_points(
                id=str(uuid4()),
                embedding=embedding,
                metadata={"content": content, **vars(metadata)},
            )
            points.append(point)

        await self.db.upsert(points=points)
