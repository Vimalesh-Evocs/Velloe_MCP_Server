from pydantic import BaseModel


class FAQSchema(BaseModel):
    question: str
    answer: str
    category: str