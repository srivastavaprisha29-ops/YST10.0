import unittest
from evidence import normalize
from grounded_planner import draft

class GroundedTests(unittest.TestCase):
    def setUp(self):
        self.sources=normalize([{"title":"A","url":"https://example.org/a","excerpt":"A measured result."}])
    def model(self,prompt,model):
        return {"scenes":[{"title":"A","narration":"A measured result.","visual_prompt":"Chart","claims":[{"text":"A measured result.","evidence":[{"source_id":self.sources[0]["id"],"quote":"A measured result.","stance":"supports"}]}]}]}
    def test_grounded(self):
        r=draft("A",self.sources,1,generate=self.model)
        self.assertEqual(r["scenes"][0]["source_ids"],[1])
        self.assertFalse(r["publication_ready"])
        self.assertFalse(r["claim_coverage_verified"])
    def test_empty(self):
        with self.assertRaises(ValueError): draft("A",[],1,generate=self.model)
    def test_fake_quote(self):
        def fake(p,m):
            d=self.model(p,m)
            d["scenes"][0]["claims"][0]["evidence"][0]["quote"]="Invented"
            return d
        self.assertTrue(draft("A",self.sources,1,generate=fake)["needs_research"])
    def test_missing_claims(self):
        def empty(p,m):
            d=self.model(p,m)
            d["scenes"][0]["claims"]=[]
            return d
        self.assertTrue(draft("A",self.sources,1,generate=empty)["needs_research"])
