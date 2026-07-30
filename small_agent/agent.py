from __future__ import annotations

from dataclasses import dataclass
import json
import re
from pathlib import Path
from typing import Any

from .context import ConversationMemory
from .models import OpenAICompatibleClient
from .prompts import build_system_prompt, build_user_prompt
from .tools import ToolRegistry


@dataclass
class AgentResult:
    final_answer: str
    steps: list[dict[str, Any]]
    terminated_reason: str


class TerminalAgent:
    def __init__(self, client: Any, workspace: str | Path = ".", max_steps: int = 6):
        self.client = client
        self.workspace = Path(workspace)
        self.max_steps = max_steps
        self.tools = ToolRegistry(self.workspace)
        self.memory = ConversationMemory(max_turns=6)

    def run(self, task: str) -> AgentResult:
        observation: str | None = None
        steps: list[dict[str, Any]] = []
        for _ in range(self.max_steps):
            prompt = self._build_prompt(task, observation)
            raw = self.client.generate(prompt)
            parsed = self._parse_response(raw)
            if parsed["action"] == "final":
                answer = parsed["answer"]
                self.memory.add("assistant", answer)
                return AgentResult(answer, steps, "completed")
            tool_name = parsed["tool"]
            arguments = parsed.get("arguments", {})
            observation = self.tools.call(tool_name, arguments)
            steps.append({"tool": tool_name, "arguments": arguments, "observation": observation})
            self.memory.add("tool", observation)
        return AgentResult("max steps reached", steps, "max_steps")

    def _build_prompt(self, task: str, observation: str | None) -> str:
        system = build_system_prompt(self.tools.available_specs())
        user = build_user_prompt(task, self.memory.summary(), observation)
        return f"{system}\n\n{user}"

    def _parse_response(self, raw: str) -> dict[str, Any]:
        text = raw.strip()
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            text = match.group(0)
        parsed = json.loads(text)
        if "action" not in parsed:
            raise ValueError("missing action")
        return parsed


def build_default_client() -> OpenAICompatibleClient:
    import os

    return OpenAICompatibleClient(
        model=os.getenv("SMALL_AGENT_MODEL", "qwen3:4b"),
        base_url=os.getenv("SMALL_AGENT_BASE_URL", "http://localhost:11434/v1"),
        api_key=os.getenv("SMALL_AGENT_API_KEY", ""),
    )

