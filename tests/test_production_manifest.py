import copy
import math
import tempfile
import unittest
from pathlib import Path

from production_manifest import load_manifest, validate_manifest
from yst import main


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.data = {"schema_version": "1.0", "project": {"id": "demo", "title": "Demo"},
                     "scenes": [{"id": "opening", "title": "Intro", "narration": "Hello world.", "source_ids": [1]}]}

    def test_valid_v1(self):
        self.assertEqual(validate_manifest(self.data)["scenes"][0]["id"], "opening")

    def test_legacy_list(self):
        scenes = [{"title": "Hello", "narration": "World"}]
        self.assertEqual(validate_manifest(scenes)["scenes"][0]["id"], "scene-001")

    def test_nonmutating(self):
        before = copy.deepcopy(self.data)
        validate_manifest(self.data)
        self.assertEqual(self.data, before)

    def test_duplicate_id(self):
        self.data["scenes"].append(copy.deepcopy(self.data["scenes"][0]))
        with self.assertRaises(ValueError):
            validate_manifest(self.data)

    def test_invalid_version(self):
        self.data["schema_version"] = "2.0"
        with self.assertRaises(ValueError):
            validate_manifest(self.data)

    def test_bool_source_id(self):
        self.data["scenes"][0]["source_ids"] = [True]
        with self.assertRaises(ValueError):
            validate_manifest(self.data)

    def test_bad_duration(self):
        for duration in (float("nan"), float("inf"), -1, True, 3601):
            with self.subTest(duration=duration):
                self.data["scenes"][0]["duration_seconds"] = duration
                with self.assertRaises(ValueError):
                    validate_manifest(self.data)

    def test_file_and_cli(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "manifest.json"
            import json
            p.write_text(json.dumps(self.data))
            self.assertEqual(load_manifest(p)["project"]["id"], "demo")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                main(["validate", str(p)])
            self.assertIn('"valid": true', out.getvalue())


if __name__ == "__main__":
    unittest.main()
