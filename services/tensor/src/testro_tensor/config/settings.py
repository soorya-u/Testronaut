from pydantic import Field, model_validator
from pydantic_settings import BaseSettings

from testro_tensor.constants.model import ModelConfig, model_mapper


class AppConfig(BaseSettings):
    QDRANT_DATABASE_API_KEY: str = Field(...)
    QDRANT_DATABASE_GRPC_HOST: str = Field(...)
    QDRANT_DATABASE_GRPC_PORT: int = Field(...)
    QDRANT_DATABASE_COLLECTION_NAME: str = Field(...)
    MODEL_NAME: str = Field(...)
    PORT: int = Field(...)

    BATCH_SIZ: int = 64
    QUEUE_TIMEOUT_SECONDS: int = 5
    MODEL_CONFIG: ModelConfig

    class Config:
        env_file = ".env"

    @model_validator(mode="before")
    @classmethod
    def resolve_model_config(cls, values):
        model_name: str = values.get("MODEL_NAME")
        if model_name not in model_mapper:
            raise ValueError(
                f"Invalid MODEL_NAME '{model_name}'. Must be one of {list(model_mapper.keys())}"
            )
        values["MODEL_CONFIG"] = model_mapper[model_name]
        return values
