import hashlib
import tempfile
import unittest
from pathlib import Path
from asset_integrity import verify_assets

class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        (self.root/"art").write_bytes(b"art")
        self.manifest={"assets":[{"id":"a","sha256":hashlib.sha256(b"art").hexdigest(),"provenance":{"rights_status":"approved"}}],"scenes":[{"shots":[{"asset_ids":["a"]}]}]}
    def test_valid(self):
        self.assertEqual(verify_assets(self.manifest,self.root,{"a":"art"})["count"],1)
    def test_tampered(self):
        (self.root/"art").write_bytes(b"changed")
        with self.assertRaises(ValueError): verify_assets(self.manifest,self.root,{"a":"art"})
    def test_unapproved(self):
        self.manifest["assets"][0]["provenance"]["rights_status"]="unreviewed"
        with self.assertRaises(ValueError): verify_assets(self.manifest,self.root,{"a":"art"})
    def test_absolute(self):
        with self.assertRaises(ValueError): verify_assets(self.manifest,self.root,{"a":str(self.root/"art")})
    def test_missing(self):
        with self.assertRaises(ValueError): verify_assets(self.manifest,self.root,{})
    def test_escape(self):
        with tempfile.TemporaryDirectory() as outside:
            p=Path(outside)/"art"
            p.write_bytes(b"art")
            (self.root/"link").symlink_to(p)
            with self.assertRaises(ValueError): verify_assets(self.manifest,self.root,{"a":"link"})
