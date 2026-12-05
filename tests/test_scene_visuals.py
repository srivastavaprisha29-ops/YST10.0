import json,tempfile,unittest
from pathlib import Path
from scene_visuals import configured
class Client:
    def submit(self,graph,bindings,operator_approved=False):
        assert operator_approved and bindings[0][2]=="A forest";return "job"
    def wait(self,job):return {"1":{"videos":[{"filename":"clip.mp4"}]}}
    def download_video(self,entry,target):Path(target).write_bytes(b"fixture")
class VisualTests(unittest.TestCase):
    def test_opt_in_budget(self):
        self.assertIsNone(configured({}))
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"config.json"
            p.write_text(json.dumps({"approved":True,"workflow":{"1":{"inputs":{"text":""}}},"prompt_node":"1","max_seconds":6}))
            render=configured({"YST_VISUAL_CONFIG":str(p)},Client())
            result=render("A forest",Path(tmp)/"clip.mp4",6)
            self.assertEqual(result["rights_status"],"unreviewed")
            with self.assertRaises(RuntimeError):render("A forest",Path(tmp)/"next.mp4",1)
