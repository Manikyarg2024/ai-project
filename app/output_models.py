from typing import Literal

from pydantic import BaseModel


class SummarizationOutput(BaseModel):
    summary: list[str]


class ExtractionOutput(BaseModel):
    company_name: str | None
    review_date: str | None
    revenue_change: str | None
    planned_action: str | None


class ClassificationOutput(BaseModel):
    label: Literal["billing", "technical", "account", "general"]
    reason: str