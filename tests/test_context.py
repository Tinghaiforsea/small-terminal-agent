import unittest

from small_agent.context import ConversationMemory


class ContextTests(unittest.TestCase):
    def test_memory_compresses_old_turns(self):
        memory = ConversationMemory(max_turns=2)
        memory.add("user", "task one")
        memory.add("assistant", "tool call")
        memory.add("tool", "observation")
        self.assertIn("task one", memory.summary())
        self.assertIn("observation", memory.summary())


if __name__ == "__main__":
    unittest.main()

