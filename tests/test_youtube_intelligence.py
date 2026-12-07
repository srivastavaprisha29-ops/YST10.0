import unittest
from youtube_intelligence import analyze
class IntelligenceTests(unittest.TestCase):
    def test_valid(self):
        data={"titles":["A","B","C"],"thumbnail":"Concept","audience":"General","hook":"Question","pacing":"Concise","risks":["A","B","C"]}
        result=analyze("topic","two words","documentary",generate=lambda *a:data)
        self.assertEqual(result["script_words"],2)
        self.assertFalse(result["measured_analytics"])
    def test_invalid(self):
        with self.assertRaises(ValueError):analyze("topic","","documentary",generate=lambda *a:{"titles":[]})
