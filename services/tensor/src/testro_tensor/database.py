import os
from typing import Any
from qdrant_client.async_qdrant_client import AsyncQdrantClient as QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client.http.models import VectorParams, Distance, PointStruct

from testro_tensor.constants.model import vector_size, EMBEDDING_MODEL_NAME


class DBClient:
    async def __init__(self):
        collection_name = self._get_collection_name()
        client = await self._get_client()
        self.client = client
        self.collection_name = collection_name

    @staticmethod
    async def _get_client():
        grpc_host = os.getenv("QDRANT_DATBASE_GRPC_HOST") or "localhost"
        grpc_port = int(os.getenv("QDRANT_DATBASE_GRPC_PORT") or 6334)
        api_key = os.getenv("QDRANT_DATBASE_API_KEY")

        client = QdrantClient(
            prefer_grpc=True, port=grpc_port, host=grpc_host, api_key=api_key
        )

        return client

    @staticmethod
    def _get_collection_name():
        return os.getenv("DRANT_COLLECTION_NAME") or "dummy-collection"

    @classmethod
    async def verify_connection(cls):
        client = await cls._get_client()
        collection_name = cls._get_collection_name()

        try:
            is_exists = await client.collection_exists(collection_name=collection_name)
            if not is_exists:
                vectors_config = VectorParams(
                    size=vector_size[EMBEDDING_MODEL_NAME],
                    distance=Distance.COSINE,
                )
                await client.create_collection(
                    collection_name=collection_name, vectors_config=vectors_config
                )
        except UnexpectedResponse as e:
            raise ConnectionError(f"Could not connect to Qdrant: {e}")

    @classmethod
    def get_points(cls, id: str, embedding: Any, metadata: dict[str, Any]):
        return PointStruct(id=id, payload=metadata, vector=embedding)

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
