import os
from transformers import AutoTokenizer, AutoModel

from testro_tensor.constants.model import MODEL_VECTOR_SIZE_MAPPER

model_name = os.environ["EMBEDDING_MODEL"]

if model_name not in MODEL_VECTOR_SIZE_MAPPER:
    raise ValueError(
        f"Invalid EMBEDDING_MODEL '{model_name}'. Must be one of {list(MODEL_VECTOR_SIZE_MAPPER.keys())}"
    )

AutoTokenizer.from_pretrained(model_name)
AutoModel.from_pretrained(model_name)
