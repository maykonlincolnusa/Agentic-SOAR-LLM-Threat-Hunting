from __future__ import annotations

from textwrap import dedent

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from agentic_soar.models import IDSAlert, InvestigationFinding, PlaybookSuggestion, TechniqueMatch


class InvestigationAgent:
    def __init__(self, openai_api_key: str | None, model_name: str) -> None:
        self.llm = None
        if openai_api_key:
            self.llm = ChatOpenAI(
                api_key=openai_api_key,
                model=model_name,
                temperature=0.1,
            )

    def investigate(
        self,
        alert: IDSAlert,
        techniques: list[TechniqueMatch],
        context_snippets: list[str],
        playbooks: list[PlaybookSuggestion],
    ) -> InvestigationFinding:
        if self.llm is None:
            return self._rule_based_finding(alert, techniques, playbooks)

        techniques_text = "\n".join(
            [f"- {t.technique_id} | {t.name} | {t.tactic} | conf={t.confidence}" for t in techniques]
        ) or "- no strong mapping"
        playbooks_text = "\n".join([f"- {p.name}" for p in playbooks]) or "- no playbook"
        context_text = "\n\n".join(context_snippets[:3]) or "No external context."

        prompt = ChatPromptTemplate.from_template(
            dedent(
                """
                You are a senior SOC investigator.
                Produce concise and actionable analysis.

                Alert:
                - id: {alert_id}
                - severity: {severity}
                - event_type: {event_type}
                - signature: {signature}
                - src: {src}
                - dst: {dst}

                MITRE candidates:
                {techniques_text}

                Candidate playbooks:
                {playbooks_text}

                Context:
                {context_text}

                Return plain text with:
                1) Executive summary (max 3 lines)
                2) Analyst notes (max 6 lines)
                3) Triage priority (P1/P2/P3/P4)
                4) Confidence as a number between 0 and 1
                """
            ).strip()
        )
        chain = prompt | self.llm
        raw = chain.invoke(
            {
                "alert_id": alert.alert_id,
                "severity": alert.severity,
                "event_type": alert.event_type,
                "signature": alert.signature,
                "src": alert.source_ip,
                "dst": alert.destination_ip,
                "techniques_text": techniques_text,
                "playbooks_text": playbooks_text,
                "context_text": context_text,
            }
        ).content

        return InvestigationFinding(
            executive_summary=str(raw).split("\n")[0][:220],
            analyst_notes=str(raw)[:1500],
            confidence=0.78 if techniques else 0.55,
            triage_priority=self._priority_from_severity(alert.severity),
        )

    def _rule_based_finding(
        self,
        alert: IDSAlert,
        techniques: list[TechniqueMatch],
        playbooks: list[PlaybookSuggestion],
    ) -> InvestigationFinding:
        top = techniques[0] if techniques else None
        top_playbook = playbooks[0].name if playbooks else "No matched playbook"
        summary = (
            f"Alert {alert.alert_id} indicates potential {top.tactic.lower()} activity ({top.technique_id})."
            if top
            else f"Alert {alert.alert_id} requires manual MITRE classification."
        )
        notes = (
            f"Signature: {alert.signature}. "
            f"Top recommendation: {top_playbook}. "
            "Validate host containment, credential exposure, and related telemetry."
        )
        confidence = min(0.65 + (0.08 * len(techniques)), 0.92) if techniques else 0.45
        return InvestigationFinding(
            executive_summary=summary,
            analyst_notes=notes,
            confidence=round(confidence, 2),
            triage_priority=self._priority_from_severity(alert.severity),
        )

    @staticmethod
    def _priority_from_severity(severity: str) -> str:
        mapping = {"critical": "P1", "high": "P1", "medium": "P2", "low": "P3"}
        return mapping.get(severity.lower(), "P4")

