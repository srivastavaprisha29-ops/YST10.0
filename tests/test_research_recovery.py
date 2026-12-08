import unittest
from research_pipeline import execute
from evidence import normalize
class RecoveryTests(unittest.TestCase):
    def test_empty(self):
        calls=[]
        def discover(topic,limit,agent):
            calls.append(topic);return {"sources":[],"provider_errors":{"wiki":"OSError"}}
        result=execute("Example",60,"test",investigator=lambda *a,**k:{"tool_results":[]},discovery=discover)
        self.assertEqual(calls,["Example"])
        self.assertEqual(result["status"],"needs_evidence")
        self.assertFalse(result["publication_ready"])
        self.assertNotIn("script",result)
    def test_prefer_excerpt(self):
        a={"url":"https://example.org/a","title":"Example","provider":"metadata","excerpt":""}
        b=dict(a,provider="excerpt",excerpt="A useful passage",evidence_scope="excerpt")
        row=normalize([a,b])[0]
        self.assertEqual(row["excerpt"],b["excerpt"])
        self.assertEqual(row["providers"],["excerpt","metadata"])
