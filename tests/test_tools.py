from pathlib import Path
import unittest

from small_agent.tools import ToolRegistry


class ToolTests(unittest.TestCase):
    def test_read_and_search_tools(self):
        root = Path(self._testMethodName).resolve()
        root.mkdir(parents=True, exist_ok=True)
        sample = root / "sample.txt"
        sample.write_text("alpha\nbeta\ngamma\n", encoding="utf-8")
        registry = ToolRegistry(root)
        found = registry.call("search_text", {"pattern": "beta", "path": "."})
        self.assertIn("beta", found)
        content = registry.call("read_file", {"path": str(sample), "start_line": 1, "end_line": 1})
        self.assertIn("alpha", content)


if __name__ == "__main__":
    unittest.main()

