from typing import Literal
from pydantic import BaseModel, Field, model_validator

from testro_tensor.constants.model import MODEL_VECTOR_SIZE_MAPPER


class ModelDefinition(BaseModel):
    model_name: str
    vector_size: Literal[768, 1024, 2048]


class ModelConfig(BaseModel):
    model_name: str
    vector_size: int = Field(default=0)

    @model_validator(mode="before")
    @classmethod
    def compute_derived(cls, data):
        model_name: str = data["model_name"]

        if model_name not in MODEL_VECTOR_SIZE_MAPPER:
            raise ValueError(
                f"Invalid EMBEDDING_MODEL '{model_name}'. Must be one of {list(MODEL_VECTOR_SIZE_MAPPER.keys())}"
            )

        data["vector_size"] = MODEL_VECTOR_SIZE_MAPPER[model_name]
        return data
