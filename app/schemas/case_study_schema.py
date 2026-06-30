from pydantic import BaseModel
from typing import List


class CaseStudyResultSchema(BaseModel):
    metric: str
    value: str


class CaseStudySchema(BaseModel):
    id: int
    title: str
    industry: str
    challenge: str
    solution: str
    outcome: str


class CaseStudyDetailSchema(BaseModel):
    case_study: CaseStudySchema
    results: List[CaseStudyResultSchema]