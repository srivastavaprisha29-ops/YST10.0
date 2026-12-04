"""PCM quality measurements and optional FFmpeg loudness normalization."""
import math
import struct
import subprocess
import wave
from pathlib import Path

def inspect(path):
    with wave.open(str(path),"rb") as w:
        if w.getsampwidth()!=2 or w.getnframes()==0: raise ValueError("Expected 16-bit PCM")
        n=w.getnframes()*w.getnchannels()
        if n>100_000_000: raise ValueError("Audio exceeds inspection budget")
        raw=w.readframes(w.getnframes())
        if len(raw)!=n*2: raise ValueError("Truncated PCM")
    peak=0;energy=0;clipped=0;quiet=0
    for (v,) in struct.iter_unpack("<h",raw):
        a=abs(v);peak=max(peak,a);energy+=v*v;clipped+=a>=32767;quiet+=a<=32
    return {"peak_dbfs":20*math.log10(peak/32768) if peak else None,"rms_dbfs":10*math.log10(energy/n/32768**2) if energy else None,"clipped_fraction":clipped/n,"quiet_fraction":quiet/n,"silent":peak==0,"review_required":peak==0 or clipped>0}

def normalize(source,target,lufs=-16):
    if not -24<=lufs<=-12: raise ValueError("Invalid loudness target")
    if Path(source).resolve()==Path(target).resolve(): raise ValueError("Use separate output")
    subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-i",str(source),"-af",f"loudnorm=I={lufs}:TP=-1.5:LRA=11","-ar","48000","-ac","1","-c:a","pcm_s16le",str(target)],check=True,timeout=180,capture_output=True)
    return inspect(target)
