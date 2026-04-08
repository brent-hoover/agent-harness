from pydantic import BaseModel


class Skill(BaseModel):
    name: str
    description: str
    metadata: dict = {}
    tags: list[str] = []
    allowed_tools: list[str] = []
    body: str = ""

