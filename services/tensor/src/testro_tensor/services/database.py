import asyncio
from typing import Any
from qdrant_client.async_qdrant_client import AsyncQdrantClient as QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client.http.models import VectorParams, Distance, PointStruct


class DatabaseService:
    def __init__(
        self,
        grpc_host: str,
        grpc_port: int,
        api_key: str,
        collection_name: str,
        vector_size: int,
    ):
        client = QdrantClient(
            prefer_grpc=True, port=grpc_port, host=grpc_host, api_key=api_key
        )

        self.client = client
        self.collection_name = collection_name
        self.vector_size = vector_size

    async def upsert(self, points: list[PointStruct]):
        await self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )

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
