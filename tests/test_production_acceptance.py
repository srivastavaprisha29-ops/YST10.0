import unittest
import tempfile
from pathlib import Path
from production_acceptance import summarize,read
from production_jobs import Queue
class AcceptanceTests(unittest.TestCase):
    def test_summary(self):
        def job(i,d,w,**extra):
            return {"id":i,"kind":"video","status":"completed","result":{"duration_seconds":d,"production_wall_seconds":w,**extra}}
        r=summarize([job("a",60,120,voice_mode="neural",generated_count=1),job("b",30,30),job("c",60,60,voice_mode="neural",generated_count=1,reused_visual_count=1),job("bad",1,0)])
        self.assertEqual(r["groups"]["all"]["jobs"],3)
        self.assertAlmostEqual(r["groups"]["all"]["finished_minutes_per_render_hour"],60*150/210)
        self.assertEqual(r["groups"]["fresh_ai_media"]["finished_minutes_per_render_hour"],30)
        self.assertFalse(r["sustained_daily_capacity_verified"])
    def test_database(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"jobs.sqlite"
            q=Queue(p)
            j=q.submit({"id":"p","revision":1},"video",{})
            q.claim()
            q.finish(j["id"],{"duration_seconds":30,"production_wall_seconds":60})
            self.assertEqual(read(p)["groups"]["all"]["jobs"],1)
