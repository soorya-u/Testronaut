import operator
from typing import Annotated
from pydantic import BaseModel


class File(BaseModel):
    file_name: str
    file_content: str


class GraphState(BaseModel):
    files: Annotated[list[File], operator.add]


class InputState(BaseModel):
    owner_name: str
    repo_name: str
    pr_number: str
