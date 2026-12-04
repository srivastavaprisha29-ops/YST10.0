"""Real eSpeak and FFmpeg integration smoke."""
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audio_pipeline import render
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        report=render([{"narration":"This is a local narration test."},{"narration":"The second scene follows the first."}],tmp)
        assert report["duration_seconds"]>0
        assert not any(r["quality"]["silent"] for r in report["scenes"])
        assert (Path(tmp)/"captions.srt").stat().st_size>0
