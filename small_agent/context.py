from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ConversationMemory:
    max_turns: int = 6
    _turns: list[tuple[str, str]] = field(default_factory=list)
    _summary: str = ""

    def add(self, role: str, content: str) -> None:
        self._turns.append((role, content))
        if len(self._turns) > self.max_turns:
            old = self._turns[:-self.max_turns]
            self._summary = self._compress(old)
            self._turns = self._turns[-self.max_turns :]

    def summary(self) -> str:
        current = "\n".join(f"{role}: {content}" for role, content in self._turns)
        if self._summary:
            return f"{self._summary}\n{current}".strip()
        return current

    def _compress(self, turns: list[tuple[str, str]]) -> str:
        highlights: list[str] = []
        for role, content in turns:
            text = content.strip().splitlines()[0][:120]
            highlights.append(f"{role}: {text}")
        return " | ".join(highlights)

