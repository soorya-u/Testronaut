from numpy import ndarray
from sentence_transformers import SentenceTransformer


class EmbeddingService:
    def __init__(self, model_name: str) -> None:
        self.model = SentenceTransformer(model_name)

    def get_embeddings(self, chunks_contents: list[str]) -> ndarray:
        embeddings = self.model.encode(chunks_contents)
        return embeddings
