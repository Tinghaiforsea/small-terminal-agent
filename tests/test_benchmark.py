import unittest
from pathlib import Path

from benchmarks.evaluator import load_tasks


class BenchmarkTests(unittest.TestCase):
    def test_tasks_load(self):
        tasks = load_tasks()
        self.assertGreaterEqual(len(tasks), 3)


if __name__ == "__main__":
    unittest.main()

