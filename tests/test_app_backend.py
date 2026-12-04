import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app_backend import create_app
class ApiTests(unittest.TestCase):
    def test_projects(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"db.sqlite"
            c=TestClient(create_app(path))
            body={"topic":"Test","duration_seconds":60,"script":"25% growth"}
            p=c.post("/projects",json=body)
            self.assertEqual(p.status_code,201)
            pid=p.json()["id"]
            self.assertEqual(TestClient(create_app(path)).get("/projects/"+pid).json()["topic"],"Test")
            self.assertEqual(c.put("/projects/"+pid+"?revision=1",json=body).json()["revision"],2)
            self.assertEqual(c.put("/projects/"+pid+"?revision=1",json=body).status_code,409)
            self.assertEqual(c.post("/projects/"+pid+"/audit",json={"bindings":[],"series":{}}).json()["audit"]["unresolved_count"],1)
    def test_stats(self):
        with tempfile.TemporaryDirectory() as tmp:
            c=TestClient(create_app(Path(tmp)/"db.sqlite",{"imf":lambda *a:{"fixture":True}}))
            self.assertEqual(c.post("/statistics",json={"provider":"imf","country":"IND","indicator":"X","start":2020,"end":2021}).json(),{"fixture":True})
            self.assertEqual(c.get("/projects/missing").status_code,404)

    def test_ai_reports(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp, patch.dict("os.environ",{"YST_USER_AGENT":"fixture"}):
            path=Path(tmp)/"db.sqlite"
            c=TestClient(create_app(path,investigator=lambda *a,**k:{"answer":"fixture"},drafter=lambda *a,**k:{"publication_ready":False}))
            body={"topic":"Test","duration_seconds":60}
            pid=c.post("/projects",json=body).json()["id"]
            self.assertEqual(c.post("/projects/"+pid+"/research",json={}).status_code,200)
            self.assertEqual(c.post("/projects/"+pid+"/draft",json={"sources":[]}).status_code,200)
            c.put("/projects/"+pid+"?revision=1",json=body)
            reports=TestClient(create_app(path)).get("/projects/"+pid+"/reports").json()
            self.assertEqual(len(reports),2)
            self.assertTrue(all(r["stale"] for r in reports))
