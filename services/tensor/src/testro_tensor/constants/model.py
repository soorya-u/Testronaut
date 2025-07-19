import enum

from pydantic import BaseModel


# TODO: Add Models Later
class Model(enum.Enum):
    GraphCodeBERT = "microsoft/graphcodebert-base"
    CodeT5Plus = ""
    UniXcoder = ""


class ModelConfig(BaseModel):
    model: Model
    vector_size: int


model_mapper: dict[str, ModelConfig] = {
    "graphcodebert": ModelConfig(model=Model.GraphCodeBERT, vector_size=768)
}
