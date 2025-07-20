from pydantic import Field, model_validator
from pydantic_settings import BaseSettings

from testro_tensor.config.model import ModelConfig


class AppConfig(BaseSettings):
    QDRANT_DATABASE_API_KEY: str = Field(...)
    QDRANT_DATABASE_GRPC_HOST: str = Field(...)
    QDRANT_DATABASE_GRPC_PORT: int = Field(...)
    QDRANT_DATABASE_COLLECTION_NAME: str = Field(...)
    EMBEDDING_MODEL: str = Field(...)
    PORT: int = Field(...)

    BATCH_SIZE: int = 64
    QUEUE_TIMEOUT_SECONDS: int = 5
    MODEL_CONFIG: ModelConfig

    class Config:
        env_file = ".env"

    @model_validator(mode="before")
    @classmethod
    def resolve_model_config(cls, values):
        values["MODEL_CONFIG"] = ModelConfig(model_name=values.get("EMBEDDING_MODEL"))
        return values
