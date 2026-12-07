"""Render a reviewed time range from a completed local video."""
import math
import subprocess
from pathlib import Path

def render(source,target,start,end):
    if not all(math.isfinite(x) for x in (start,end)) or not 0<=start<end or not 1<=end-start<=180:
        raise ValueError("Invalid clip range")
    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(source)]))
    if end>duration:raise ValueError("Clip exceeds source duration")
    target=Path(target)
    subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-ss",str(start),"-i",str(source),"-t",str(end-start),"-map","0:v:0","-map","0:a:0","-vf","scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(target)],check=True,timeout=900)
    subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(target),"-f","null","-"],check=True,timeout=900)
    return {"start":start,"end":end,"width":720,"height":1280,"publication_ready":False}
