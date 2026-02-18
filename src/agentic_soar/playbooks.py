from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from agentic_soar.models import PlaybookSuggestion, TechniqueMatch


@dataclass
class PlaybookDefinition:
    playbook_id: str
    name: str
    description: str
    severity: str
    techniques: set[str]
    tactics: set[str]
    steps: list[str]


class PlaybookRecommender:
    def __init__(self, playbook_file: Path) -> None:
        self.playbook_file = playbook_file
        self.playbooks = self._load()

    def _load(self) -> list[PlaybookDefinition]:
        with self.playbook_file.open("r", encoding="utf-8") as file:
            payload: dict[str, Any] = yaml.safe_load(file) or {}

        output: list[PlaybookDefinition] = []
        for row in payload.get("playbooks", []):
            triggers = row.get("triggers", {})
            output.append(
                PlaybookDefinition(
                    playbook_id=row["playbook_id"],
                    name=row["name"],
                    description=row["description"],
                    severity=str(row.get("severity", "medium")).lower(),
                    techniques=set(triggers.get("techniques", [])),
                    tactics=set(triggers.get("tactics", [])),
                    steps=list(row.get("steps", [])),
                )
            )
        return output

    def recommend(
        self,
        severity: str,
        techniques: list[TechniqueMatch],
        limit: int = 3,
    ) -> list[PlaybookSuggestion]:
        technique_ids = {item.technique_id for item in techniques}
        tactics = {item.tactic for item in techniques}

        scored: list[tuple[int, PlaybookDefinition]] = []
        for playbook in self.playbooks:
            score = 0
            score += 30 if playbook.severity == severity.lower() else 0
            score += 20 if playbook.techniques.intersection(technique_ids) else 0
            score += 15 if playbook.tactics.intersection(tactics) else 0
            if score > 0:
                scored.append((score, playbook))

        ranked = sorted(scored, key=lambda row: row[0], reverse=True)[:limit]
        return [
            PlaybookSuggestion(
                playbook_id=playbook.playbook_id,
                name=playbook.name,
                description=playbook.description,
                priority=index + 1,
                steps=playbook.steps,
            )
            for index, (_, playbook) in enumerate(ranked)
        ]

