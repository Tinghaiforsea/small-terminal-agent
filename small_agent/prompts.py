from __future__ import annotations

from .tools import ToolSpec


def build_system_prompt(tools: list[ToolSpec]) -> str:
    tool_lines = "\n".join(
        f"- {tool.name}: {tool.description} params={tool.parameters}" for tool in tools
    )
    return (
        "You are a terminal agent for small language models.\n"
        "Return only JSON with either action=tool or action=final.\n"
        "When using a tool, format: "
        '{"action":"tool","tool":"NAME","arguments":{...}}\n'
        "When finishing, format: "
        '{"action":"final","answer":"..."}\n'
        "Available tools:\n"
        f"{tool_lines}"
    )


def build_user_prompt(task: str, memory: str, observation: str | None) -> str:
    parts = [f"Task: {task}"]
    if memory:
        parts.append(f"Memory:\n{memory}")
    if observation:
        parts.append(f"Latest observation:\n{observation}")
    return "\n\n".join(parts)

