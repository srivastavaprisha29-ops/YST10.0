import unittest
from local_preflight import report
class PreflightTests(unittest.TestCase):
    def test_model(self):
        r=report(fetch=lambda url:{"models":[{"name":"qwen2.5:7b"}]})
        self.assertTrue(r["model_available"])
        self.assertFalse(r["publication_ready"])
    def test_unavailable(self):
        def fail(url):raise OSError("offline")
        self.assertFalse(report(fetch=fail)["ollama_reachable"])
