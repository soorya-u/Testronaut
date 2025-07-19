from numpy import ndarray
from sentence_transformers import SentenceTransformer

from testro_tensor.constants.model import Model


class EmbeddingService:
    def __init__(self, model_name: Model) -> None:
        self.model = SentenceTransformer(model_name.value)

    def get_embeddings(self, chunks_contents: list[str]) -> ndarray:
        embeddings = self.model.encode(chunks_contents)
        return embeddings
