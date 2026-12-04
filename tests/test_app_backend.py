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
