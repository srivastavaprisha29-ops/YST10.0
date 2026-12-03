"""Machine-checkable baseline for local narrated video exports."""
import argparse
import json
import math
import re
import subprocess
from pathlib import Path

def seconds(stamp):
    h,m,s,ms = map(int, re.split("[:,]", stamp))
    if m >= 60 or s >= 60 or ms >= 1000:
        raise ValueError("Invalid subtitle timestamp")
    return h*3600+m*60+s+ms/1000

def assess(probe, captions, expected_scenes):
    streams = probe.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    duration = float(probe["format"]["duration"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid media duration")
    if len(video)!=1 or len(audio)!=1 or video[0].get("codec_name")!="h264" or audio[0].get("codec_name")!="aac":
        raise ValueError("Expected one H264 video and one AAC audio stream")
    if (video[0].get("width"),video[0].get("height")) != (1280,720):
        raise ValueError("Unexpected baseline resolution")
    blocks = re.split(r"\n\s*\n", captions.strip())
    if len(blocks)!=expected_scenes:
        raise ValueError("Unexpected caption count")
    end = 0
    for i, block in enumerate(blocks,1):
        lines=block.splitlines()
        if len(lines)<3 or lines[0]!=str(i) or not any(x.strip() for x in lines[2:]):
            raise ValueError("Invalid caption block")
        match=re.fullmatch(r"(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})",lines[1])
        if not match:
            raise ValueError("Invalid caption timing")
        start, stop=map(seconds,match.groups())
        if start < end or stop <= start or abs(start-end)>0.1:
            raise ValueError("Caption overlap, gap or invalid duration")
        end=stop
    if abs(duration-end)>0.5:
        raise ValueError("Caption end differs from media duration by more than 0.5 seconds")
    return {"passed":True,"duration_seconds":duration,"caption_count":len(blocks),"caption_end_seconds":end,"resolution":[1280,720]}

def inspect(path, expected_scenes):
    path=Path(path)
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-map","0:v:0","-map","0:a:0","-f","null","-"],check=True)
    return assess(probe,path.with_suffix(".srt").read_text(encoding="utf-8"),expected_scenes)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("video",type=Path)
    p.add_argument("--scenes",type=int,required=True)
    a=p.parse_args()
    print(json.dumps(inspect(a.video,a.scenes),indent=2))
