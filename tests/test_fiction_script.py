import unittest
from fiction_script import draft
class FictionTests(unittest.TestCase):
    def test_draft(self):
        r=draft("A fictional moon city",60,"cinematic","",generate=lambda *a:{"scenes":[{"narration":"A city dreamed beneath the moon."}]})
        self.assertTrue(r["fictional"])
        self.assertFalse(r["publication_ready"])
        self.assertEqual(r["sources"],[])
    def test_invalid(self):
        with self.assertRaises(ValueError):draft("Story",60,"cinematic","",generate=lambda *a:{"scenes":[]})
