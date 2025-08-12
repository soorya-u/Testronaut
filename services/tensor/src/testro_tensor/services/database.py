import logging
from typing import Any
from urllib.parse import urlparse
from qdrant_client.async_qdrant_client import AsyncQdrantClient as QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client.http.models import VectorParams, Distance, PointStruct

log = logging.getLogger(__name__)


class DatabaseService:
    def __init__(
        self,
        grpc_url: str,
        api_key: str,
        collection_name: str,
        vector_size: int,
    ):
        parsed_url = urlparse(grpc_url)

        client = QdrantClient(
            prefer_grpc=True,
            port=parsed_url.port,
            host=parsed_url.hostname,
            api_key=api_key,
            https=False,
        )

        self.client = client
        self.collection_name = collection_name
        self.vector_size = vector_size

    async def upsert(self, points: list[PointStruct]):
        try:
            await self.client.upsert(
                collection_name=self.collection_name,
                points=points,
            )
        except Exception as e:
            log.debug(f"unable to upsert to qdrant db: {e}")

    async def search_chunks(self, query: Any, limit: int) -> list[dict[str, Any]]:
        points = await self.client.search(
            query_vector=query,
            collection_name=self.collection_name,
            limit=limit,
            with_payload=True,
        )

        return [p.payload or {} for p in points]

    def get_points(self, id: str, embedding: Any, metadata: dict[str, Any]):
        return PointStruct(id=id, payload=metadata, vector=embedding)

    async def verify_collection(self):
        try:
            is_exists = await self.client.collection_exists(
                collection_name=self.collection_name
            )
            if not is_exists:
                vectors_config = VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE,
                )
                await self.client.create_collection(
                    collection_name=self.collection_name, vectors_config=vectors_config
                )
        except UnexpectedResponse as e:
            raise ConnectionError(f"Could not connect to Qdrant: {e}")
