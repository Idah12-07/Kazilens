from typing import Literal
from pydantic import BaseModel, Field

Answer = Literal["yes", "no", "unknown"]
SIGNALS = ["upfront_fee", "withdrawal_fee", "deposit_tiers", "high_withdrawal_threshold", "recruitment_required",
           "guaranteed_earnings", "withdrawal_terms_unclear", "organisation_verifiable", "asks_for_credentials"]


class AssessmentRequest(BaseModel):
    opportunity_title: str = Field(default="", max_length=120)
    organisation: str = Field(default="", max_length=120)
    description: str = Field(default="", max_length=5000)
    upfront_fee: Answer = "unknown"
    withdrawal_fee: Answer = "unknown"
    deposit_tiers: Answer = "unknown"
    high_withdrawal_threshold: Answer = "unknown"
    recruitment_required: Answer = "unknown"
    guaranteed_earnings: Answer = "unknown"
    withdrawal_terms_unclear: Answer = "unknown"
    organisation_verifiable: Answer = "unknown"
    asks_for_credentials: Answer = "unknown"


class Indicator(BaseModel):
    key: str
    title: str
    points: int | None = None
    severity: Literal["critical", "high", "medium"]
    explanation: str


class AssessmentResponse(BaseModel):
    score: int
    band: Literal["stop_verify", "caution", "no_major_warning"]
    label: str
    summary: str
    indicators: list[Indicator]
    unknowns: list[str]
    next_steps: list[str]
    disclaimer: str
    extracted_facts: list[str] = Field(default_factory=list)
    web_evidence: list[dict] = Field(default_factory=list)
    knowledge_sources: list[dict] = Field(default_factory=list)
    feature_status: dict = Field(default_factory=dict)
    notes: list[str] = Field(default_factory=list)
    domain_checks: list[dict] = Field(default_factory=list)
    ai_explanation: str = ""
