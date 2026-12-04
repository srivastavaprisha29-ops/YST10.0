"""Local scene narration with measured PCM timing and explicit provider selection."""
import re
import subprocess
import tempfile
import wave
import hashlib
import os
from pathlib import Path

def espeak(text,output,voice="en-us",speed=150):
    subprocess.run(["espeak-ng","-v",voice,"-s",str(speed),"-w",str(output),"--stdin"],input=text,text=True,check=True,timeout=120,capture_output=True)

def produce(scenes,output,voice="en-us",speed=150,synthesize=espeak):
    if not re.fullmatch(r"[A-Za-z0-9_+.-]{1,40}",voice) or voice.startswith("-"): raise ValueError("Invalid voice")
    if type(speed) is not int or not 80<=speed<=300: raise ValueError("Invalid speed")
    if not isinstance(scenes,list) or not 1<=len(scenes)<=100: raise ValueError("Invalid scenes")
    root=Path(output)
    root.mkdir(parents=True,exist_ok=True)
    rows=[]
    elapsed=0
    for i,scene in enumerate(scenes,1):
        text=scene["narration"]
        if not isinstance(text,str) or not text.strip() or len(text)>10000: raise ValueError("Invalid narration")
        target=root/f"scene-{i:03d}.wav"
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            wav=Path(tmp)/"speech.wav"
            synthesize(text,wav,voice,speed)
            with wave.open(str(wav),"rb") as audio:
                frames,rate=audio.getnframes(),audio.getframerate()
                if frames<=0 or rate<=0 or audio.getsampwidth()!=2: raise ValueError("Expected nonempty 16-bit PCM")
                duration=frames/rate
                if duration>600: raise ValueError("Scene audio too long")
                pcm=audio.readframes(frames)
                if len(pcm)!=frames*audio.getnchannels()*2 or not any(pcm): raise ValueError("Truncated or silent audio")
            digest=hashlib.sha256(wav.read_bytes()).hexdigest()
            os.replace(wav,target)
        rows.append({"scene":i,"file":target.name,"sha256":digest,"start_seconds":elapsed,"end_seconds":elapsed+duration,"duration_seconds":duration,"narration":text})
        elapsed+=duration
    return {"voice":voice,"speed":speed,"scenes":rows,"duration_seconds":elapsed,"timing_basis":"measured_pcm","publication_ready":False}

def srt(report):
    def stamp(t):
        ms=round(t*1000)
        h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    return "\n\n".join(f'{r["scene"]}\n{stamp(r["start_seconds"])} --> {stamp(r["end_seconds"])}\n{r["narration"].replace(chr(10)," ")}' for r in report["scenes"])+"\n"
