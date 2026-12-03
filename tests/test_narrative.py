import unittest
from narrative import brief,quality,produce
from evidence import normalize

class NarrativeTests(unittest.TestCase):
    def test_budget(self):
        b=brief("Topic","short",60)
        self.assertEqual(sum(x["word_budget"] for x in b["outline"]),150)
        self.assertEqual(b["outline"][0]["role"],"hook")
    def test_invalid_duration(self):
        with self.assertRaises(ValueError): brief("Topic","short",600)
    def test_quality(self):
        b=brief("Topic","short",15)
        q=quality({"scenes":[{"narration":"same"}]*3,"needs_research":True},b)
        self.assertIn("duplicate_narration",q["flags"])
        self.assertIn("duration_outside_target",q["flags"])
    def test_refinement(self):
        sources=normalize([{"title":"A","url":"https://example.org/a","excerpt":"Evidence."}])
        calls=[]
        def model(prompt,name):
            return {"scenes":[{"title":str(i),"narration":"Claim.","visual_prompt":"Image","claims":[{"text":"Claim.","evidence":[]}]} for i in range(3)]}
        def research(query):
            calls.append(query)
            return {"sources":normalize([{"title":"B","url":"https://example.net/b","excerpt":"More evidence."}])}
        r=produce(brief("Topic","short",15),sources,generate=model,research=research,max_rounds=1)
        self.assertEqual(len(r["history"]),2)
        self.assertEqual(calls,["Claim."])
        self.assertFalse(r["publication_ready"])
