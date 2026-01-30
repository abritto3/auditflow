from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class RuleMatch:
    rule_id: str
    severity: str
    message: str


class RuleEngine:
    def __init__(self, path: str = "rules/policies.yml"):
        self.path = Path(path)

    def load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        data = yaml.safe_load(self.path.read_text(encoding="utf-8")) or {}
        return data.get("rules", [])

    def evaluate(self, event: dict[str, Any]) -> list[RuleMatch]:
        matches: list[RuleMatch] = []
        for rule in self.load():
            match = rule.get("match", {})
            ok = True
            for k, v in match.items():
                if event.get(k) != v:
                    ok = False
                    break
            if ok:
                matches.append(
                    RuleMatch(
                        rule_id=rule.get("id", "unknown"),
                        severity=rule.get("severity", "low"),
                        message=rule.get("message", "rule matched"),
                    )
                )
        return matches
