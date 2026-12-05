"""Render an explicitly reviewed script into a local preview video."""
import json
import re
import subprocess
import tempfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from audio_pipeline import render
from av_timeline import plan,assemble
from animation_render import render as animate

def produce(script,topic,root,stage=lambda x:None):
    paragraphs=[p.strip() for p in re.split(r"\n\s*\n",script) if p.strip()]
    scenes=[]
    for p in paragraphs:
        words=p.split()
        for i in range(0,len(words),120):
            scenes.append({"narration":" ".join(words[i:i+120]),"title":topic})
    if not 1<=len(scenes)<=100: raise ValueError("Script must contain 1–100 scenes")
    root=Path(root)
    root.parent.mkdir(parents=True,exist_ok=True)
    if root.exists(): raise FileExistsError(root)
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        work=Path(tmp)/"production";work.mkdir()
        stage("narration")
        audio=render(scenes,work/"audio")
        timeline=plan(audio,scenes)
        stage("visuals")
        clips=[]
        for i,s in enumerate(scenes,1):
            im=Image.new("RGB",(1280,720),(20,30,45));d=ImageDraw.Draw(im)
            font=ImageFont.load_default(size=36)
            import textwrap
            d.text((80,65),"\n".join(textwrap.wrap(topic[:160],45)),font=font,fill="white")
            d.text((80,260),"\n".join(textwrap.wrap(s["narration"][:220],55)),font=font,fill=(190,210,230))
            d.text((80,640),f"Scene {i} / {len(scenes)}",font=font,fill="white")
            still=work/f"visual-{i}.png";im.save(still)
            clip=work/f"visual-{i}.mp4";animate(still,clip,seconds=1,motion="hold");clips.append(clip)
        stage("assembly")
        assemble(audio,work/"audio",clips,work/"raw.mp4")
        stage("verification")
        subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(work/"raw.mp4"),"-i",str(work/"audio"/"captions.srt"),"-map","0:v","-map","0:a","-map","1:0","-c:v","copy","-c:a","copy","-c:s","mov_text","-movflags","+faststart",str(work/"video.mp4")],check=True,timeout=900,capture_output=True)
        subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(work/"video.mp4"),"-f","null","-"],check=True,timeout=900,capture_output=True)
        duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(work/"video.mp4")]))
        if abs(duration-audio["duration_seconds"])>max(.3,.08*len(scenes)): raise ValueError("Video duration mismatch")
        result={"duration_seconds":duration,"scene_count":len(scenes),"visual_mode":"baseline_text_cards","audio_review_required":audio["review_required"],"publication_ready":False}
        (work/"timeline.json").write_text(json.dumps(timeline))
        (work/"raw.mp4").unlink()
        work.rename(root)
    return result
