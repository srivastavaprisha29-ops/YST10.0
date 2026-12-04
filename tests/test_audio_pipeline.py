import tempfile
import unittest
import wave
from pathlib import Path
from audio_pipeline import render

def speech(text,path,voice,speed):
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes(bytes([1,1])*4800)
def norm(source,target):
    target.write_bytes(source.read_bytes())
class PipelineTests(unittest.TestCase):
    def test_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=render([{"narration":"One"},{"narration":"Two"}],tmp,synthesize=speech,normalizer=norm)
            self.assertAlmostEqual(r["duration_seconds"],0.2)
            self.assertAlmostEqual(r["scenes"][1]["start_seconds"],0.1)
            self.assertTrue((Path(tmp)/"captions.srt").exists())
            self.assertFalse(r["publication_ready"])
            with self.assertRaises(ValueError):render([{"narration":"One"}],tmp,synthesize=speech,normalizer=norm)
