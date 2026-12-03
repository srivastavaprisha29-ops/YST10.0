import unittest
from narrative import brief
from storyboard import export,digest

class StoryboardTests(unittest.TestCase):
    def report(self):
        return {"brief":brief("Topic","short",15),"draft":{"scenes":[{"title":str(i),"narration":"A useful sentence.","visual_prompt":"Diagram","source_ids":[1]} for i in range(3)],"source_index":[{"index":1,"id":"a","url":"https://example.org"}],"claim_reports":[],"needs_research":True}}
    def test_export(self):
        b=export(self.report(),"demo")
        self.assertFalse(b["publication_ready"])
        self.assertEqual(len(b["asset_requests"]),3)
        for s in b["manifest"]["scenes"]:
            self.assertEqual(s["shots"][-1]["end_seconds"],s["duration_seconds"])
            self.assertEqual(s["shots"][0]["start_seconds"],0)
    def test_revision(self):
        a=export(self.report(),"demo")
        self.assertEqual(a,export(self.report(),"demo"))
        b=export(self.report(),"demo",a["revision"])
        self.assertNotEqual(a["revision"],b["revision"])
    def test_bad_ref(self):
        r=self.report()
        r["draft"]["scenes"][0]["source_ids"]=[2]
        with self.assertRaises(ValueError): export(r,"demo")
