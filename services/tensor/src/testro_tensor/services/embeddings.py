import asyncio
from numpy import ndarray
from sentence_transformers import SentenceTransformer


class EmbeddingService:
    def __init__(self, model_name: str) -> None:
        self.model = SentenceTransformer(model_name)

    async def get_embeddings(self, chunks_contents: list[str]) -> ndarray:
        loop = asyncio.get_running_loop()
        embeddings = await loop.run_in_executor(
            None, self.model.encode, chunks_contents
        )
        return embeddings
