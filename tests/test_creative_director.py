import unittest
from creative_director import direct
class DirectorTests(unittest.TestCase):
    def fixture(self,prompt,model):
        self.assertIn("vintage",prompt)
        return {"title":"Title","hook":"Hook","scenes":[{"purpose":"Intro","visual_prompt":"Archive","camera":"Pan","narration":"Draft"} for _ in range(3)]}
    def test_plan(self):
        p=direct("Topic",60,"vintage","Slow",generate=self.fixture)
        self.assertEqual(len(p["scenes"]),3)
        self.assertFalse(p["publication_ready"])
    def test_preserve_script(self):
        p=direct("Topic",60,"vintage","Slow","Original",generate=self.fixture)
        self.assertTrue(all(not s["narration"] for s in p["scenes"]))
    def test_invalid(self):
        with self.assertRaises(ValueError):
            direct("Topic",60,"vintage","Slow",generate=lambda *a:{})
