import asyncio
import logging
from asyncio import Queue
from uuid import uuid4
from qdrant_client.http.models import PointStruct
from dependency_injector.wiring import inject, Provide

from testro_tensor.services.embeddings import EmbeddingService

from testro_tensor.services.database import DatabaseService
from testro_tensor.generated import Chunk
from testro_tensor.constants.metadata import metadata_fields

log = logging.getLogger(__name__)


class ChunkConsumer:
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

    async def consume(self) -> None:
        batch: list[Chunk] = []
        while True:
            try:
                item = await asyncio.wait_for(
                    self.queue.get(), timeout=self.queue_timeout_seconds
                )

                log.debug(f"recieved item from queue: {item.metadata.name}")

                batch.append(item)
                log.debug("item appended to batch")

                if len(batch) >= self.batch_size:
                    log.debug("batch size requirement met. processing the batch")
                    await self._process_batch(batch=batch)
                    batch.clear()

            except asyncio.TimeoutError:
                if batch:
                    log.debug(f"processing the remaining batch of length: {len(batch)}")
                    await self._process_batch(batch=batch)
                    batch.clear()

    async def _process_batch(self, batch: list[Chunk]):
        contents = [b.content for b in batch]
        embeddings = await self.transformer.get_embeddings(contents)
        metadatas = [b.metadata for b in batch]
        points: list[PointStruct] = []

        for content, embedding, metadata in zip(contents, embeddings, metadatas):
            metadata_dict = {
                k: getattr(metadata, k) for k in metadata_fields if hasattr(metadata, k)
            }

            point = self.db.get_points(
                id=str(uuid4()),
                embedding=embedding,
                metadata={"content": content, **metadata_dict},
            )
            points.append(point)

        log.debug(f"appended {len(points)} points to qdrant")

        await self.db.upsert(points=points)
