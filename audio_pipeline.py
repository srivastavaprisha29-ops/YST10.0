"""Integrated scene audio production with measured normalized timing."""
import hashlib
import shutil
from scene_reuse import digest
import json
import tempfile
import wave
from pathlib import Path
from narration import produce,srt,espeak
from audio_quality import normalize,inspect

def render(scenes,output,voice="en-us",speed=150,synthesize=espeak,normalizer=normalize,reuse_root=None,voice_identity=None):
    root=Path(output)
    root.mkdir(parents=True,exist_ok=True)
    if any(root.iterdir()): raise ValueError("Audio output must be empty")
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        work=Path(tmp)
        previous={}
        if reuse_root and voice_identity:
            try:
                prior=json.loads((Path(reuse_root)/"audio.json").read_text())
                if prior.get("voice_identity")==voice_identity and prior["voice"]==voice and prior["speed"]==speed:
                    previous={r["narration"]:r for r in prior["scenes"]}
            except (OSError,ValueError,KeyError,TypeError):pass
        rows=[];elapsed=0;reused=0
        for i,item in enumerate(scenes,1):
            text=item["narration"];name=f"scene-{i:03d}.wav";target=work/name
            old=previous.get(text);copied=False
            if old:
                try:
                    base=Path(reuse_root).resolve();source=(base/old["file"]).resolve()
                    if source.is_relative_to(base) and digest(source)==old["sha256"]:
                        shutil.copyfile(source,target);copied=digest(target)==old["sha256"]
                except (OSError,ValueError,KeyError,TypeError):pass
            if copied:reused+=1
            else:
                target.unlink(missing_ok=True)
                raw=produce([item],work/f"raw-{i}",voice,speed,synthesize)
                normalizer(work/f"raw-{i}"/raw["scenes"][0]["file"],target)
            scene={"scene":i,"file":name,"narration":text}
            quality=inspect(target)
            with wave.open(str(target),"rb") as w:
                if w.getframerate()!=48000 or w.getnchannels()!=1: raise ValueError("Unexpected normalized format")
                duration=w.getnframes()/w.getframerate()
            rows.append({**scene,"sha256":hashlib.sha256(target.read_bytes()).hexdigest(),"start_seconds":elapsed,"end_seconds":elapsed+duration,"duration_seconds":duration,"quality":quality})
            elapsed+=duration
        report={"voice_identity":voice_identity,"reused_audio_count":reused,"voice":voice,"speed":speed,"scenes":rows,"duration_seconds":elapsed,"timing_basis":"normalized_pcm","review_required":any(r["quality"]["review_required"] for r in rows),"publication_ready":False}
        (work/"captions.srt").write_text(srt(report),encoding="utf-8")
        (work/"audio.json").write_text(json.dumps(report,allow_nan=False,indent=2),encoding="utf-8")
        for name in [r["file"] for r in rows]+["captions.srt","audio.json"]:
            (work/name).replace(root/name)
    return report
