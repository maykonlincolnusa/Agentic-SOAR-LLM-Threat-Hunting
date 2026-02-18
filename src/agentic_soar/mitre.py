from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from agentic_soar.models import IDSAlert, TechniqueMatch


@dataclass
class TechniqueDefinition:
    technique_id: str
    name: str
    tactic: str
    keywords: list[str]


class MitreMapper:
    def __init__(self, mapping_file: Path) -> None:
        self.mapping_file = mapping_file
        self.techniques = self._load()

    def _load(self) -> list[TechniqueDefinition]:
        with self.mapping_file.open("r", encoding="utf-8") as file:
            payload: dict[str, Any] = yaml.safe_load(file) or {}

        output: list[TechniqueDefinition] = []
        for row in payload.get("techniques", []):
            output.append(
                TechniqueDefinition(
                    technique_id=row["technique_id"],
                    name=row["name"],
                    tactic=row["tactic"],
                    keywords=[str(k).lower() for k in row.get("keywords", [])],
                )
            )
        return output

    def map_alert(self, alert: IDSAlert) -> list[TechniqueMatch]:
        searchable = " ".join(
            [
                alert.event_type.lower(),
                alert.signature.lower(),
                str(alert.raw_event).lower(),
            ]
        )
        matches: list[TechniqueMatch] = []

        for technique in self.techniques:
            hit_keywords = [kw for kw in technique.keywords if kw in searchable]
            if not hit_keywords:
                continue

            confidence = min(0.35 + (0.12 * len(hit_keywords)), 0.95)
            matches.append(
                TechniqueMatch(
                    technique_id=technique.technique_id,
                    name=technique.name,
                    tactic=technique.tactic,
                    confidence=round(confidence, 2),
                    reason=f"Matched keywords: {', '.join(hit_keywords)}",
                )
            )

        return sorted(matches, key=lambda item: item.confidence, reverse=True)

