from collections.abc import Callable
from typing import Any

from pydantic import BaseModel


class ToolParameter(BaseModel):
    type: str
    description: str

class ToolParameters(BaseModel):
    type: str = "object"
    properties: dict[str, ToolParameter]
    required: list[str] = []

class ToolFunction(BaseModel):
    name: str
    description: str
    parameters: ToolParameters

class Tool(BaseModel):
    type: str = "function"
    function: ToolFunction
    handler: Callable[[dict], Any]
    model_config = {"arbitrary_types_allowed": True}