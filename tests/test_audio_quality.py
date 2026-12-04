import tempfile
import unittest
import wave
import struct
from pathlib import Path
from audio_quality import inspect
from neural_voice import pronunciation,Piper,digest
class AudioTests(unittest.TestCase):
    def test_pcm(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"a.wav"
            with wave.open(str(p),"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes(struct.pack("<hhh",0,32767,-32768))
            r=inspect(p)
            self.assertAlmostEqual(r["clipped_fraction"],2/3)
            self.assertTrue(r["review_required"])
    def test_pronunciation(self):
        self.assertEqual(pronunciation("AI AIX AI",{"AI":"A I"}),"A I AIX A I")
    def test_model_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"model";p.write_bytes(b"fixture")
            with self.assertRaises(ValueError):Piper(p,p,"bad",digest(p))
