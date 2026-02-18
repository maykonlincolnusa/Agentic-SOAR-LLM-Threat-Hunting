from __future__ import annotations

from fastapi import Depends, FastAPI, Header, HTTPException, status
import structlog

from agentic_soar.config import Settings, get_settings
from agentic_soar.logging_setup import configure_logging
from agentic_soar.models import IDSAlert, InvestigationReport
from agentic_soar.orchestrator import ThreatHuntingOrchestrator


settings = get_settings()
configure_logging(settings.log_level)
logger = structlog.get_logger(__name__)

app = FastAPI(
    title="Agentic SOAR + LLM Threat Hunting",
    version="0.1.0",
    description="Autonomous SOC investigation API with MITRE ATT&CK and playbook recommendation.",
)
orchestrator = ThreatHuntingOrchestrator(settings)


def validate_api_key(
    x_api_key: str | None = Header(default=None),
    app_settings: Settings = Depends(get_settings),
) -> None:
    if x_api_key != app_settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key.",
        )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name, "environment": settings.environment}


@app.post("/v1/alerts/ingest", response_model=InvestigationReport, dependencies=[Depends(validate_api_key)])
def ingest_alert(alert: IDSAlert) -> InvestigationReport:
    logger.info(
        "processing_alert",
        alert_id=alert.alert_id,
        severity=alert.severity,
        event_type=alert.event_type,
    )
    report = orchestrator.process_alert(alert)
    logger.info(
        "alert_processed",
        alert_id=alert.alert_id,
        mapped_techniques=len(report.mitre_matches),
        suggested_playbooks=len(report.suggested_playbooks),
    )
    return report

