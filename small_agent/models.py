from __future__ import annotations

from dataclasses import dataclass
import json
import os
from typing import Any, Callable, Iterable
from urllib import request


@dataclass
class ModelResponse:
    text: str


class ScriptedClient:
    def __init__(self, responses: Iterable[str]):
        self._responses = list(responses)
        self._index = 0

    def generate(self, prompt: str) -> str:
        if self._index >= len(self._responses):
            return '{"action":"final","answer":"script exhausted"}'
        response = self._responses[self._index]
        self._index += 1
        return response


class OpenAICompatibleClient:
    def __init__(self, model: str, base_url: str, api_key: str | None = None, timeout: int = 60):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.timeout = timeout

    def generate(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.0,
        }
        data = json.dumps(payload).encode("utf-8")
        req = request.Request(
            f"{self.base_url}/chat/completions",
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}" if self.api_key else "",
            },
            method="POST",
        )
        with request.urlopen(req, timeout=self.timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        return body["choices"][0]["message"]["content"]

