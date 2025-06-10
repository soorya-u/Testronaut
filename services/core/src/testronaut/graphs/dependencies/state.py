import operator
from typing import Annotated
from pydantic import BaseModel, Field


class InputState(BaseModel):
    owner_name: str = Field(description="Name of the Owner of the Repository")
    repo_name: str = Field(description="Name of the Repository")
    pr_number: str = Field(description="Pull request Number")


class File(BaseModel):
    file_name: str
    file_content: str


class GraphState(BaseModel):
    files: Annotated[list[File], operator.add]
