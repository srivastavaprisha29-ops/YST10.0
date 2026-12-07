import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from scene_visuals import configured
class Client:
    def submit(self,*args,**kwargs):return "fixture"
    def wait(self,job):return {"1":{"images":[{"filename":"test.png","type":"output"}]}}
    def download_image(self,entry,target):Image.new("RGB",(32,32)).save(target)
class ImageWorkflowTests(unittest.TestCase):
    def test_image_route(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);cfg=p/"config.json"
            cfg.write_text(json.dumps({"approved":True,"mode":"image","workflow":{"1":{"inputs":{"text":""}}},"prompt_node":"1","max_seconds":10}))
            with patch("animation_render.render",side_effect=lambda source,target,**kw:Path(target).write_bytes(b"clip")):
                result=configured({"YST_VISUAL_CONFIG":str(cfg)},Client())("test",p/"clip.mp4",2)
            self.assertEqual(result["mode"],"image")
            self.assertEqual(len(result["source_sha256"]),64)
            self.assertFalse(result["publication_ready"])
