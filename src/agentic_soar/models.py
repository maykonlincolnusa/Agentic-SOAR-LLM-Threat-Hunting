from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class IDSAlert(BaseModel):
    alert_id: str
    timestamp: datetime
    severity: str = Field(pattern="^(low|medium|high|critical)$")
    event_type: str
    signature: str
    source_ip: str
    destination_ip: str
    raw_event: dict[str, Any] = Field(default_factory=dict)


class TechniqueMatch(BaseModel):
    technique_id: str
    name: str
    tactic: str
    confidence: float
    reason: str


class PlaybookSuggestion(BaseModel):
    playbook_id: str
    name: str
    description: str
    priority: int
    steps: list[str]


class InvestigationFinding(BaseModel):
    executive_summary: str
    analyst_notes: str
    confidence: float
    triage_priority: str


class InvestigationReport(BaseModel):
    alert: IDSAlert
    mitre_matches: list[TechniqueMatch]
    context_snippets: list[str]
    findings: InvestigationFinding
    suggested_playbooks: list[PlaybookSuggestion]

