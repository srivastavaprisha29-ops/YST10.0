import tempfile,unittest,json
from pathlib import Path
from scene_reuse import digest,reuse,key
class ReuseTests(unittest.TestCase):
    def test_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"visual-1.mp4";source.write_bytes(b"clip")
            k=key({"narration":"a"},{},"documentary",1,2,1,"baseline")
            (root/"scene-assets.json").write_text(json.dumps({"1":{"key":k,"sha256":digest(source)}}))
            target=root/"copy.mp4"
            self.assertIsNotNone(reuse(root,1,k,target))
            self.assertIsNone(reuse(root,1,"different",target))
            source.write_bytes(b"changed")
            self.assertIsNone(reuse(root,1,k,target))
