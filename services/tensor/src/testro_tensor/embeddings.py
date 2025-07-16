from numpy import ndarray
from sentence_transformers import SentenceTransformer

from testro_tensor.constants.model import EMBEDDING_MODEL_NAME


class CodeTransformer:
    def __init__(self) -> None:
        self.model = SentenceTransformer(EMBEDDING_MODEL_NAME.value)

    def get_embeddings(self, chunks_contents: list[str]) -> ndarray:
        embeddings = self.model.encode(chunks_contents)
        return embeddings
