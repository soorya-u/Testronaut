from queue import Queue
from dependency_injector.containers import DeclarativeContainer
from dependency_injector.providers import Configuration, Singleton
from testro_tensor.config.settings import AppConfig
from testro_tensor.services.database import DatabaseService
from testro_tensor.services.embeddings import EmbeddingService
from testro_tensor.generated import Chunk


class Container(DeclarativeContainer):
    config = Configuration(pydantic_settings=[AppConfig()])  # type: ignore

    work_queue = Singleton(Queue[Chunk])

    embedding_service = Singleton(
        EmbeddingService, model_name=config.MODEL_CONFIG.model_name
    )
    database_service = Singleton(
        DatabaseService,
        grpc_host=config.QDRANT_DATABASE_GRPC_HOST,
        grpc_port=config.QDRANT_DATABASE_GRPC_PORT,
        api_key=config.QDRANT_DATABASE_API_KEY,
        collection_name=config.QDRANT_DATBASE_COLLECTION_NAME,
        vector_size=config.MODEL_CONFIG.vector_size,
    )
