from pathlib import Path
import unittest

from small_agent.agent import TerminalAgent
from small_agent.models import ScriptedClient


class AgentTests(unittest.TestCase):
    def test_agent_runs_one_tool_then_finishes(self):
        client = ScriptedClient([
            '{"action":"tool","tool":"write_file","arguments":{"path":"demo.txt","content":"hello"}}',
            '{"action":"final","answer":"done"}',
        ])
        workspace = Path(self._testMethodName).resolve()
        workspace.mkdir(parents=True, exist_ok=True)
        agent = TerminalAgent(client=client, workspace=workspace)
        result = agent.run("create a demo file")
        self.assertEqual(result.final_answer, "done")
        self.assertTrue((workspace / "demo.txt").exists())


if __name__ == "__main__":
    unittest.main()

