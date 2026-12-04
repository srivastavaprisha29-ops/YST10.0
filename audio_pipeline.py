"""Integrated scene audio production with measured normalized timing."""
import hashlib
import json
import tempfile
import wave
from pathlib import Path
from narration import produce,srt,espeak
from audio_quality import normalize,inspect

def render(scenes,output,voice="en-us",speed=150,synthesize=espeak,normalizer=normalize):
    root=Path(output)
    root.mkdir(parents=True,exist_ok=True)
    if any(root.iterdir()): raise ValueError("Audio output must be empty")
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        work=Path(tmp)
        raw=produce(scenes,work/"raw",voice,speed,synthesize)
        rows=[];elapsed=0
        for scene in raw["scenes"]:
            target=work/scene["file"]
            normalizer(work/"raw"/scene["file"],target)
            quality=inspect(target)
            with wave.open(str(target),"rb") as w:
                if w.getframerate()!=48000 or w.getnchannels()!=1: raise ValueError("Unexpected normalized format")
                duration=w.getnframes()/w.getframerate()
            rows.append({**scene,"sha256":hashlib.sha256(target.read_bytes()).hexdigest(),"start_seconds":elapsed,"end_seconds":elapsed+duration,"duration_seconds":duration,"quality":quality})
            elapsed+=duration
        report={"voice":voice,"speed":speed,"scenes":rows,"duration_seconds":elapsed,"timing_basis":"normalized_pcm","review_required":any(r["quality"]["review_required"] for r in rows),"publication_ready":False}
        (work/"captions.srt").write_text(srt(report),encoding="utf-8")
        (work/"audio.json").write_text(json.dumps(report,allow_nan=False,indent=2),encoding="utf-8")
        for name in [r["file"] for r in rows]+["captions.srt","audio.json"]:
            (work/name).replace(root/name)
    return report
