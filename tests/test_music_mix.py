import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
from music_mix import mix
from neural_voice import digest
class MusicTests(unittest.TestCase):
    def test_missing(self):
        with self.assertRaises(ValueError):mix("a","b",env={})
    def test_approved(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);track=p/"music.wav";track.write_bytes(b"fixture")
            config=p/"music.json";data={"path":str(track),"sha256":digest(track),"license":"fixture","approved":True}
            config.write_text(json.dumps(data))
            with patch("music_mix.subprocess.run") as run:
                result=mix("a","b",env={"YST_MUSIC_CONFIG":str(config)})
                self.assertIn("sidechaincompress"," ".join(run.call_args.args[0]))
            self.assertTrue(result["review_required"])
            track.write_bytes(b"changed")
            with self.assertRaises(ValueError):mix("a","b",env={"YST_MUSIC_CONFIG":str(config)})
