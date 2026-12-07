"""Render an explicitly reviewed script into a local preview video."""
import json
import os
import time
import shutil
from scene_reuse import key,digest,reuse
import re
import subprocess
import tempfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from audio_pipeline import render
from music_mix import mix
from neural_voice import configured as configured_voice
from evidence_visuals import select,artwork
from scene_visuals import configured
from av_timeline import plan,assemble
from animation_render import render as animate

def produce(script,topic,root,stage=lambda x:None,evidence=None,aesthetic="documentary",storyboard=None,voice_mode="standard",speed=150,music=False,music_level=0.15,transition='cut',reuse_root=None,regenerate_scene=0):
    started=time.monotonic();timings={};active=None;mark=started
    notify=stage
    def stage(name):
        nonlocal active,mark
        now=time.monotonic()
        if active:timings[active]=timings.get(active,0)+now-mark
        active=name;mark=now;notify(name)
    paragraphs=[p.strip() for p in re.split(r"\n\s*\n",script) if p.strip()]
    charts=select(script,evidence)
    scenes=[]
    cursor=0
    for p in paragraphs:
        words=p.split()
        for i in range(0,len(words),120):
            narration=" ".join(words[i:i+120])
            # Map exact original word spans, not approximate numeric matches.
            matches=list(re.finditer(r"\S+",p))
            offset=script.index(p,cursor)
            start=offset+matches[i].start()
            end=offset+matches[min(i+119,len(matches)-1)].end()
            scenes.append({"narration":narration,"title":topic,"chart":next((c for c in charts if start<=c["start"] and c["end"]<=end),None)})
        cursor=offset+len(p)
    if not 1<=len(scenes)<=100: raise ValueError("Script must contain 1–100 scenes")
    directions=storyboard or []
    if directions and len(directions)!=len(scenes):
        raise ValueError("Storyboard must match narration scene count")
    if directions and any(" ".join(d.get("narration","").split())!=s["narration"] for d,s in zip(directions,scenes)):
        raise ValueError("Storyboard narration differs from reviewed script")
    root=Path(root)
    root.parent.mkdir(parents=True,exist_ok=True)
    if root.exists(): raise FileExistsError(root)
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        work=Path(tmp)/"production";work.mkdir()
        stage("narration")
        if voice_mode=="neural":
            voice=configured_voice()
            if voice is None:raise ValueError("Neural voice requires YST_VOICE_CONFIG")
            audio=render(scenes,work/"audio",voice="piper",speed=speed,synthesize=voice) # Neural caching disabled until model identity is verified
        elif voice_mode=="standard":
            executable=shutil.which("espeak-ng");ffmpeg=shutil.which("ffmpeg")
            identity="normalized-v1:"+digest(executable)+":"+digest(ffmpeg) if executable and ffmpeg else None
            audio=render(scenes,work/"audio",speed=speed,reuse_root=Path(reuse_root)/"audio" if reuse_root else None,voice_identity=identity)
        else:raise ValueError("Unsupported voice mode")
        timeline=plan(audio,scenes)
        stage("visuals")
        clips=[]
        visual_records=[]
        generator=configured()
        config=os.environ.get('YST_VISUAL_CONFIG')
        config_hash=digest(config) if config else 'baseline'
        manifest={};reused=0
        if not 0<=regenerate_scene<=len(scenes):raise ValueError('Invalid scene number')
        for i,s in enumerate(scenes,1):
            direction=directions[i-1] if directions else {}
            clip=work/f'visual-{i}.mp4'
            identity=key(s,direction,aesthetic,i,len(scenes),audio['scenes'][i-1]['duration_seconds'],config_hash)
            old=reuse(reuse_root,i,identity,clip) if i!=regenerate_scene else None
            if old:
                manifest[str(i)]=old;reused+=1;clips.append(clip)
                if old.get('generated'):visual_records.append({'scene':i,'generated':old['generated']})
                continue
            palettes={"vintage documentary":(55,43,31),"minimalist motion graphics":(15,15,18),"cinematic editorial":(24,20,30),"scientific visualization":(12,38,54)}
            im=Image.new("RGB",(1280,720),palettes.get(aesthetic.casefold(),(20,30,45)));d=ImageDraw.Draw(im)
            font=ImageFont.load_default(size=36)
            import textwrap
            d.text((80,65),"\n".join(textwrap.wrap(topic[:160],45)),font=font,fill="white")
            d.text((80,260),"\n".join(textwrap.wrap(s["narration"][:220],55)),font=font,fill=(190,210,230))
            d.text((80,640),f"Scene {i} / {len(scenes)}",font=font,fill="white")
            if s["chart"]: im=artwork(s["chart"])
            if generator and not s["chart"]:
                clip=work/f"visual-{i}.mp4"
                prompt="Illustrative scene, no text. Aesthetic: "+aesthetic+". Content: "+s["narration"][:1500]
                if direction:prompt=("Aesthetic: "+aesthetic+". "+direction["visual_prompt"]+". Camera: "+direction["camera"])[:2000]
                record=generator(prompt,clip,max(1,round(audio["scenes"][i-1]["duration_seconds"])))
                visual_records.append({"scene":i,"generated":record})
                manifest[str(i)]={"key":identity,"sha256":digest(clip),"generated":record}
                clips.append(clip)
                continue
            still=work/f"visual-{i}.png";im.save(still)
            clip=work/f"visual-{i}.mp4";animate(still,clip,seconds=1,motion="zoom" if "zoom" in direction.get("camera","").lower() else "pan" if "pan" in direction.get("camera","").lower() else "hold");clips.append(clip)
            manifest[str(i)]={"key":identity,"sha256":digest(clip),"generated":None}
        (work/"scene-assets.json").write_text(json.dumps(manifest))
        stage("assembly")
        assemble(audio,work/"audio",clips,work/"raw.mp4",transition=transition)
        music_record=None
        if music:
            stage("soundtrack mixing")
            music_record=mix(work/"raw.mp4",work/"mixed.mp4",music_level)
            (work/"mixed.mp4").replace(work/"raw.mp4")
        stage("verification")
        subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(work/"raw.mp4"),"-i",str(work/"audio"/"captions.srt"),"-map","0:v","-map","0:a","-map","1:0","-c:v","copy","-c:a","copy","-c:s","mov_text","-movflags","+faststart",str(work/"video.mp4")],check=True,timeout=900,capture_output=True)
        subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(work/"video.mp4"),"-f","null","-"],check=True,timeout=900,capture_output=True)
        duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(work/"video.mp4")]))
        if abs(duration-audio["duration_seconds"])>max(.3,.08*len(scenes)): raise ValueError("Video duration mismatch")
        wall=time.monotonic()-started
        timings[active]=timings.get(active,0)+time.monotonic()-mark
        result={"production_wall_seconds":wall,"stage_seconds":timings,"finished_minutes_per_hour":duration/max(wall,0.001)*60,"reused_audio_count":audio.get("reused_audio_count",0),"duration_seconds":duration,"scene_count":len(scenes),"visual_mode":"generated_visuals_and_evidence_charts" if visual_records else "evidence_charts_and_text_cards","aesthetic":aesthetic,"storyboard_scene_count":len(directions),"generated_image_count":sum(v["generated"].get("mode")=="image" for v in visual_records),"generated_count":len(visual_records),"chart_count":sum(bool(s["chart"]) for s in scenes),"reused_visual_count":reused,"transition":transition,"music":music_record,"voice_mode":voice_mode,"narration_speed":speed,"audio_review_required":audio["review_required"],"publication_ready":False}
        (work/"timeline.json").write_text(json.dumps(timeline))
        (work/"visual-evidence.json").write_text(json.dumps([{"scene":i,"chart":s["chart"]} for i,s in enumerate(scenes,1) if s["chart"]]+visual_records))
        (work/"raw.mp4").unlink()
        work.rename(root)
    return result
