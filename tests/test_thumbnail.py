import tempfile,unittest
from pathlib import Path
from PIL import Image
from thumbnail import render
class ThumbnailTests(unittest.TestCase):
    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"thumbnail.jpg"
            result=render("A new perspective","",p,"center")
            with Image.open(p) as im:self.assertEqual(im.size,(1280,720))
            self.assertLessEqual(result["bytes"],2000000)
            self.assertFalse(result["ai_background"])
    def test_invalid(self):
        with self.assertRaises(ValueError):render("","",Path("unused.jpg"))
