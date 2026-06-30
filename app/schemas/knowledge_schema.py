from pydantic import BaseModel


class KnowledgeSchema(BaseModel):
    title: str
    content: str
    source: str