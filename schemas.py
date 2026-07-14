from typing import Any

from pydantic import BaseModel, Field, field_validator


class SiteRequest(BaseModel):
    latitude: float = Field(ge=18, le=72)
    longitude: float = Field(ge=-180, le=-65)
    site_name: str = Field(default="Candidate site", min_length=1, max_length=80)

    @field_validator("site_name")
    @classmethod
    def strip_site_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("site_name cannot be blank")
        return value


class Evidence(BaseModel):
    label: str
    value: str
    source: str | None = None
    source_url: str | None = None
    confidence: str | None = None


class AnalysisResponse(BaseModel):
    site_name: str
    score: int = Field(ge=0, le=100)
    verdict: str
    summary: str
    strengths: list[str]
    cautions: list[str]
    evidence: list[Evidence]
    raw_fields: dict[str, Any]

