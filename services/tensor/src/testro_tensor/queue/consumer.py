import asyncio
from queue import Queue
import queue
import threading
from typing import override
from uuid import uuid4
from qdrant_client.http.models import PointStruct

from testro_tensor.database import DBClient
from testro_tensor.embeddings import CodeTransformer
from testro_tensor.constants.consumer import BATCH_SIZE, QUEUE_TIMEOUT_SECONDS
from testro_tensor.generated import Chunk


class EmbeddingConsumer(threading.Thread):
    def __init__(self, queue: Queue[Chunk]) -> None:
        super().__init__()
        self.daemon = True
        self.queue = queue
        self.transformer = CodeTransformer()
        self.db = DBClient()

    @override
    def run(self) -> None:
        batch: list[Chunk] = []
        while True:
            try:
                item = self.queue.get(timeout=QUEUE_TIMEOUT_SECONDS)

                batch.append(item)

                if len(batch) < BATCH_SIZE:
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
            point = DBClient.get_points(
                id=str(uuid4()),
                embedding=embedding,
                metadata={"content": content, **vars(metadata)},
            )
            points.append(point)

        await self.db.upsert(points=points)
