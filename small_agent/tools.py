from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import re
import subprocess
from typing import Any, Callable


@dataclass
class ToolResult:
    success: bool
    output: str
    error: str = ""


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: dict[str, Any]


class ToolRegistry:
    def __init__(self, workspace: str | Path | None = None):
        self.workspace = Path(workspace or ".").resolve()
        self._tools: dict[str, Callable[..., ToolResult]] = {
            "list_files": self.list_files,
            "read_file": self.read_file,
            "search_text": self.search_text,
            "write_file": self.write_file,
            "replace_text": self.replace_text,
            "run_command": self.run_command,
        }

    def available_specs(self) -> list[ToolSpec]:
        return [
            ToolSpec("list_files", "List files under a directory.", {"path": "string", "limit": "integer"}),
            ToolSpec("read_file", "Read a file with line numbers.", {"path": "string", "start_line": "integer", "end_line": "integer"}),
            ToolSpec("search_text", "Search for a regular expression in text files.", {"pattern": "string", "path": "string"}),
            ToolSpec("write_file", "Create or overwrite a file.", {"path": "string", "content": "string"}),
            ToolSpec("replace_text", "Replace a substring in a file.", {"path": "string", "old": "string", "new": "string"}),
            ToolSpec("run_command", "Run a shell command in the workspace.", {"command": "string", "cwd": "string"}),
        ]

    def call(self, name: str, arguments: dict[str, Any]) -> str:
        if name not in self._tools:
            raise ValueError(f"unknown tool: {name}")
        result = self._tools[name](**arguments)
        status = "OK" if result.success else "ERROR"
        tail = f"\n{result.error}" if result.error else ""
        return f"[{status}] {result.output}{tail}".strip()

    def _resolve(self, path: str | os.PathLike[str]) -> Path:
        candidate = Path(path)
        if not candidate.is_absolute():
            candidate = (self.workspace / candidate).resolve()
        return candidate

    def list_files(self, path: str = ".", limit: int = 200) -> ToolResult:
        root = self._resolve(path)
        if not root.exists():
            return ToolResult(False, "", f"path does not exist: {root}")
        items: list[str] = []
        for current, _, files in os.walk(root):
            for filename in files:
                items.append(str(Path(current, filename).relative_to(root)))
                if len(items) >= limit:
                    return ToolResult(True, "\n".join(items))
        return ToolResult(True, "\n".join(items))

    def read_file(self, path: str, start_line: int = 1, end_line: int | None = None) -> ToolResult:
        resolved = self._resolve(path)
        try:
            lines = resolved.read_text(encoding="utf-8").splitlines()
        except Exception as exc:
            return ToolResult(False, "", str(exc))
        end_line = end_line or len(lines)
        start = max(start_line - 1, 0)
        segment = lines[start:end_line]
        numbered = [f"{idx + start_line}: {line}" for idx, line in enumerate(segment)]
        return ToolResult(True, "\n".join(numbered))

    def search_text(self, pattern: str, path: str = ".") -> ToolResult:
        root = self._resolve(path)
        try:
            regex = re.compile(pattern)
        except re.error as exc:
            return ToolResult(False, "", f"invalid regex: {exc}")
        matches: list[str] = []
        for current, _, files in os.walk(root):
            for filename in files:
                target = Path(current, filename)
                try:
                    content = target.read_text(encoding="utf-8").splitlines()
                except Exception:
                    continue
                for line_no, line in enumerate(content, start=1):
                    if regex.search(line):
                        matches.append(f"{target.relative_to(root)}:{line_no}: {line}")
        return ToolResult(True, "\n".join(matches) if matches else "no matches")

    def write_file(self, path: str, content: str) -> ToolResult:
        target = self._resolve(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return ToolResult(True, f"wrote {target}")

    def replace_text(self, path: str, old: str, new: str) -> ToolResult:
        target = self._resolve(path)
        try:
            content = target.read_text(encoding="utf-8")
        except Exception as exc:
            return ToolResult(False, "", str(exc))
        if old not in content:
            return ToolResult(False, "", "substring not found")
        target.write_text(content.replace(old, new, 1), encoding="utf-8")
        return ToolResult(True, f"updated {target}")

    def run_command(self, command: str, cwd: str = ".") -> ToolResult:
        banned = ["rm -rf", "del /s", "format ", "shutdown", "mkfs", "powershell -enc"]
        normalized = command.lower()
        if any(item in normalized for item in banned):
            return ToolResult(False, "", "blocked by safety filter")
        workdir = self._resolve(cwd)
        try:
            completed = subprocess.run(
                command,
                cwd=workdir,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
            )
        except Exception as exc:
            return ToolResult(False, "", str(exc))
        output = (completed.stdout or "") + (completed.stderr or "")
        return ToolResult(completed.returncode == 0, output.strip(), f"exit code {completed.returncode}" if completed.returncode else "")

