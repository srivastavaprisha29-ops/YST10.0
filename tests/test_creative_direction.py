import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app_backend import create_app
from research_pipeline import execute

class CreativeDirectionTests(unittest.TestCase):
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            with TestClient(create_app(Path(tmp)/"db.sqlite")) as client:
                p=client.post("/projects",json={"topic":"Test","duration_seconds":60,"aesthetic":"vintage","creative_brief":"Slow pacing"}).json()
                self.assertEqual(client.get("/projects/"+p["id"]).json()["creative_brief"],"Slow pacing")
                self.assertEqual(p["aesthetic"],"vintage")
    def test_draft_constraints(self):
        seen={}
        stages=[]
        def draft(spec,*args,**kwargs):
            seen.update(spec)
            return {"draft":{"scenes":[{"narration":"A test scene."}]}}
        execute("topic",60,"fixture",investigator=lambda *a,**k:{"tool_results":[{"status":"ok","tool":"research","result":{"sources":[{"id":"a","excerpt":"example"}]}}]},drafter=draft,aesthetic="vintage",creative_brief="Slow pacing",stage=stages.append)
        self.assertEqual(seen["style"],"vintage")
        self.assertEqual(seen["creative_brief"],"Slow pacing")
        self.assertEqual(stages,["research","writing","numerical audit","correction review"])
