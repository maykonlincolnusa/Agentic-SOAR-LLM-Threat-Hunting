from datetime import datetime, timezone

from agentic_soar.config import Settings
from agentic_soar.models import IDSAlert
from agentic_soar.orchestrator import ThreatHuntingOrchestrator


def test_pipeline_maps_techniques_and_playbooks() -> None:
    settings = Settings(
        openai_api_key=None,
        model_name="gpt-4.1-mini",
    )
    orchestrator = ThreatHuntingOrchestrator(settings)

    alert = IDSAlert(
        alert_id="ids-test-001",
        timestamp=datetime.now(timezone.utc),
        severity="high",
        event_type="lateral_movement",
        signature="SMB brute force and failed login attempts",
        source_ip="10.0.1.10",
        destination_ip="10.0.2.15",
        raw_event={"sensor": "suricata"},
    )
    report = orchestrator.process_alert(alert)

    assert report.alert.alert_id == "ids-test-001"
    assert len(report.mitre_matches) >= 1
    assert len(report.suggested_playbooks) >= 1
    assert report.findings.triage_priority in {"P1", "P2", "P3", "P4"}

