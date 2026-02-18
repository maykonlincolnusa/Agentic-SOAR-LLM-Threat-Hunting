from __future__ import annotations

from agentic_soar.config import Settings
from agentic_soar.investigator import InvestigationAgent
from agentic_soar.knowledge import KnowledgeRetriever
from agentic_soar.mitre import MitreMapper
from agentic_soar.models import IDSAlert, InvestigationReport
from agentic_soar.playbooks import PlaybookRecommender


class ThreatHuntingOrchestrator:
    def __init__(self, settings: Settings) -> None:
        self.mitre_mapper = MitreMapper(settings.mitre_mapping_file)
        self.playbook_recommender = PlaybookRecommender(settings.playbooks_file)
        self.knowledge_retriever = KnowledgeRetriever(
            knowledge_dir=settings.knowledge_dir,
            openai_api_key=settings.openai_api_key,
            model_name=settings.model_name,
        )
        self.investigator = InvestigationAgent(
            openai_api_key=settings.openai_api_key,
            model_name=settings.model_name,
        )

    def process_alert(self, alert: IDSAlert) -> InvestigationReport:
        mitre_matches = self.mitre_mapper.map_alert(alert)
        context_query = (
            f"Investigate IDS alert {alert.signature} with focus on "
            f"{', '.join([m.technique_id for m in mitre_matches]) or 'initial triage'}."
        )
        context = self.knowledge_retriever.query(context_query, limit=3)
        playbooks = self.playbook_recommender.recommend(alert.severity, mitre_matches, limit=3)
        findings = self.investigator.investigate(
            alert=alert,
            techniques=mitre_matches,
            context_snippets=context,
            playbooks=playbooks,
        )
        return InvestigationReport(
            alert=alert,
            mitre_matches=mitre_matches,
            context_snippets=context,
            findings=findings,
            suggested_playbooks=playbooks,
        )

