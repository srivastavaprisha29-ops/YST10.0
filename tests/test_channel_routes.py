import unittest
import logging
import tempfile
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from app_backend import create_app,CallbackLogFilter

class ChannelRoutes(unittest.TestCase):
    def test_origin_and_missing_config(self):
        with tempfile.TemporaryDirectory() as root, patch.dict("os.environ",{},clear=True):
            with TestClient(create_app(Path(root)/"db.sqlite")) as client:
                self.assertEqual(client.post("/channel-auth/start").status_code,403)
                self.assertEqual(client.post("/channel-auth/start",headers={"Origin":"http://127.0.0.1:8000"}).status_code,503)
                self.assertEqual(client.get("/channel-auth/callback?state=wrong&code=fixture").status_code,400)
                self.assertEqual(client.post("/channel-auth/disconnect",headers={"Origin":"https://example.org"}).status_code,403)
                self.assertEqual(client.post("/channel-auth/disconnect",headers={"Origin":"http://127.0.0.1:8000"}).status_code,200)
    def test_redaction(self):
        record=logging.LogRecord("uvicorn.access",20,"",0,"%s",("/channel-auth/callback?code=secret",),None)
        self.assertTrue(CallbackLogFilter().filter(record))
        self.assertNotIn("secret",record.getMessage())
