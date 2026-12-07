import unittest,tempfile,json
from pathlib import Path
from neural_voice import configured,digest
class VoiceConfigTests(unittest.TestCase):
    def test_absent(self):
        self.assertIsNone(configured({}))
    def test_approval_and_hashes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);m=p/"voice.onnx";c=p/"voice.json";f=p/"config.json"
            m.write_bytes(b"fixture");c.write_text("{}")
            data={"model":str(m),"config":str(c),"model_sha256":digest(m),"config_sha256":digest(c)}
            f.write_text(json.dumps(data))
            with self.assertRaises(ValueError):configured({"YST_VOICE_CONFIG":str(f)})
            data["approved"]=True;f.write_text(json.dumps(data))
            self.assertIsNotNone(configured({"YST_VOICE_CONFIG":str(f)}))
            m.write_bytes(b"changed")
            with self.assertRaises(ValueError):configured({"YST_VOICE_CONFIG":str(f)})
