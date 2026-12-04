import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app_backend import create_app
class WorkspaceTests(unittest.TestCase):
    def test_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            c=TestClient(create_app(Path(tmp)/"db.sqlite"))
            self.assertIn("YST Studio",c.get("/").text)
            self.assertEqual(c.get("/workspace/app.js").status_code,200)
            self.assertEqual(c.get("/workspace/style.css").status_code,200)
            self.assertEqual(c.get("/workspace/missing").status_code,404)
