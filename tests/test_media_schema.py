import copy
import unittest
from production_manifest import validate_manifest

class MediaTests(unittest.TestCase):
    def setUp(self):
        self.data={"schema_version":"1.0","project":{"id":"p","title":"Demo"},"assets":[{"id":"a","kind":"image","provenance":{"origin":"original","source":"local artwork","license":"owned","rights_status":"unreviewed"}}],"scenes":[{"title":"Scene","narration":"Hello","duration_seconds":5,"shots":[{"id":"s","start_seconds":0,"end_seconds":5,"asset_ids":["a"],"visual_prompt":"Artwork"}]}]}
    def test_roundtrip(self):
        normalized=validate_manifest(self.data)
        self.assertEqual(validate_manifest(normalized),normalized)
        self.assertEqual(normalized["scenes"][0]["shots"][0]["asset_ids"],["a"])
    def test_unknown_asset(self):
        self.data["scenes"][0]["shots"][0]["asset_ids"]=["missing"]
        with self.assertRaises(ValueError): validate_manifest(self.data)
    def test_overlap(self):
        shot=copy.deepcopy(self.data["scenes"][0]["shots"][0])
        shot["id"]="s2"
        self.data["scenes"][0]["shots"].append(shot)
        with self.assertRaises(ValueError): validate_manifest(self.data)
    def test_rights_evidence(self):
        self.data["assets"][0]["provenance"]["rights_status"]="approved"
        with self.assertRaises(ValueError): validate_manifest(self.data)
    def test_scene_bounds(self):
        self.data["scenes"][0]["shots"][0]["end_seconds"]=6
        with self.assertRaises(ValueError): validate_manifest(self.data)
    def test_duplicate_asset(self):
        self.data["assets"].append(copy.deepcopy(self.data["assets"][0]))
        with self.assertRaises(ValueError): validate_manifest(self.data)
