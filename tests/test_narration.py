import tempfile
import unittest
import wave
from narration import produce,srt
def fixture(text,path,voice,speed):
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes(b"\x01\x00"*8000)
class NarrationTests(unittest.TestCase):
    def test_timing(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=produce([{"narration":"One"},{"narration":"Two"}],tmp,synthesize=fixture)
            self.assertEqual(r["duration_seconds"],2)
            self.assertEqual(r["scenes"][1]["start_seconds"],1)
            self.assertIn("00:00:01,000 --> 00:00:02,000",srt(r))
    def test_invalid_voice(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError): produce([{"narration":"One"}],tmp,voice="-bad",synthesize=fixture)
