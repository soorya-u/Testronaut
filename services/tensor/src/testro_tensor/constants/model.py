import enum


# TODO: Add Models Later
class ModelType(enum.Enum):
    GraphCodeBERT = "microsoft/graphcodebert-base"
    CodeT5Plus = ""
    UniXcoder = ""

vector_size: dict[ModelType, int] = {ModelType.GraphCodeBERT: 768}

EMBEDDING_MODEL_NAME = ModelType.GraphCodeBERT
