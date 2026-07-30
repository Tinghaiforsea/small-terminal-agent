from __future__ import annotations

import os
from pathlib import Path

from small_agent.agent import TerminalAgent
from small_agent.models import OpenAICompatibleClient
from small_agent.real_model_check import diagnose_model_endpoint


def main() -> int:
    model = os.getenv("SMALL_AGENT_MODEL", "qwen3:4b")
    base_url = os.getenv("SMALL_AGENT_BASE_URL", "http://localhost:11434/v1")
    task = os.getenv("SMALL_AGENT_TASK", "Read README.md and summarize the project purpose.")

    diagnosis = diagnose_model_endpoint(base_url, model)
    print("MODEL CHECK:")
    print(diagnosis.message)
    if not diagnosis.ok:
        print("\nTo use Ollama on Windows:")
        print("1. Install Ollama from https://ollama.com")
        print("2. Run: ollama pull qwen3:4b")
        print("3. Run this script again from the project root.")
        return 1

    client = OpenAICompatibleClient(model=model, base_url=base_url)
    agent = TerminalAgent(client=client, workspace=Path("."))
    result = agent.run(task)

    print("\nFINAL ANSWER:")
    print(result.final_answer)
    print("\nTOOL STEPS:")
    for index, step in enumerate(result.steps, start=1):
        print(f"{index}. {step['tool']} {step['arguments']}")
        print(step["observation"][:800])
    print("\nTERMINATED:", result.terminated_reason)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

