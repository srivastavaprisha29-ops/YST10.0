import unittest
from research_pipeline import execute
class PipelineTests(unittest.TestCase):
    def test_missing_evidence(self):
        r=execute("topic",60,"fixture",investigator=lambda *a,**k:{"tool_results":[]})
        self.assertEqual(r["status"],"needs_evidence")
        self.assertFalse(r["publication_ready"])
    def test_draft_audit(self):
        inv=lambda *a,**k:{"tool_results":[{"status":"ok","tool":"research","result":{"sources":[{"id":"a","excerpt":"example"}]}}]}
        draft=lambda *a,**k:{"draft":{"scenes":[{"narration":"Growth was 25%."}]}}
        r=execute("topic",60,"fixture",investigator=inv,drafter=draft)
        self.assertEqual(r["audit"]["unresolved_count"],1)
        self.assertEqual(r["status"],"review_required")
        self.assertFalse(r["publication_ready"])
