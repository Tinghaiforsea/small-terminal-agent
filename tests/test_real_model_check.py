import json
import unittest
from urllib.error import URLError

from small_agent.real_model_check import diagnose_model_endpoint


class FakeHTTP:
    def __init__(self, body=None, error=None):
        self.body = body or {}
        self.error = error

    def get_json(self, url):
        if self.error:
            raise self.error
        return self.body


class RealModelCheckTests(unittest.TestCase):
    def test_reports_connection_refused_as_service_missing(self):
        result = diagnose_model_endpoint(
            base_url="http://localhost:11434/v1",
            model="qwen3:4b",
            http=FakeHTTP(error=URLError("connection refused")),
        )

        self.assertFalse(result.ok)
        self.assertIn("No model service is reachable", result.message)

    def test_reports_model_present_when_listed(self):
        result = diagnose_model_endpoint(
            base_url="http://localhost:11434/v1",
            model="qwen3:4b",
            http=FakeHTTP(body={"data": [{"id": "qwen3:4b"}]}),
        )

        self.assertTrue(result.ok)
        self.assertIn("qwen3:4b", result.message)


if __name__ == "__main__":
    unittest.main()
