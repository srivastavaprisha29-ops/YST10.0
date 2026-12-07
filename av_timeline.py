"""Allocate visual shots using measured audio, then assemble synchronized video."""
import hashlib
import math
import subprocess
import tempfile
import wave
from pathlib import Path

def plan(report,scenes,max_shot=6):
    if not 1<=max_shot<=30 or len(report["scenes"])!=len(scenes) or not scenes: raise ValueError("Invalid timeline")
    elapsed=0;shots=[]
    for i,(audio,scene) in enumerate(zip(report["scenes"],scenes),1):
        d=audio["duration_seconds"]
        if not math.isfinite(d) or not 0<d<=600 or audio["scene"]!=i or abs(audio["start_seconds"]-elapsed)>0.001 or abs(audio["end_seconds"]-elapsed-d)>0.001: raise ValueError("Invalid audio timing")
        if audio["narration"]!=scene["narration"]: raise ValueError("Narration mismatch")
        n=math.ceil(d/max_shot)
        for j in range(n):
            shots.append({"id":f"s{i:03d}-{j+1:03d}","scene":i,"start_seconds":elapsed+d*j/n,"end_seconds":elapsed+d*(j+1)/n,"visual_prompt":scene.get("visual_prompt",scene.get("title",""))})
        elapsed+=d
    if abs(report["duration_seconds"]-elapsed)>0.001: raise ValueError("Invalid total duration")
    return {"shots":shots,"duration_seconds":elapsed,"timing_basis":"measured_audio","publication_ready":False}

def scene_filter(duration,index,count,transition):
    if transition not in ('cut','fade'):raise ValueError('Unsupported transition')
    base='scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24'
    if transition=='fade' and count>1:
        length=min(0.35,duration/4)
        if index>1:base+=f',fade=t=in:st=0:d={length:.6f}'
        if index<count:base+=f',fade=t=out:st={duration-length:.6f}:d={length:.6f}'
    return base

def assemble(report,audio_root,visuals,output,transition='cut'):
    """One trusted local visual clip per scene; loop or trim to actual speech."""
    root=Path(audio_root).resolve(strict=True);output=Path(output).resolve()
    if output.exists(): raise FileExistsError(output)
    if not report["scenes"] or len(visuals)!=len(report["scenes"]): raise ValueError("Missing scene visuals")
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        work=Path(tmp);parts=[]
        for i,(row,visual) in enumerate(zip(report["scenes"],visuals),1):
            if row["scene"]!=i or row["file"]!=f"scene-{i:03d}.wav": raise ValueError("Invalid audio filename")
            audio=(root/row["file"]).resolve(strict=True)
            if audio.parent!=root or hashlib.sha256(audio.read_bytes()).hexdigest()!=row["sha256"]: raise ValueError("Audio integrity failure")
            with wave.open(str(audio),"rb") as w: duration=w.getnframes()/w.getframerate()
            if not 0<duration<=600 or abs(duration-row["duration_seconds"])>0.001: raise ValueError("Audio duration mismatch")
            part=work/f"{i:03d}.mp4"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-stream_loop","-1","-i",str(Path(visual).resolve(strict=True)),"-i",str(audio),"-map","0:v:0","-map","1:a:0","-vf",scene_filter(duration,i,len(visuals),transition),"-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-ac","1","-t",str(duration),str(part)],check=True,timeout=900,capture_output=True)
            parts.append(part.name)
        listing=work/"concat.txt";listing.write_text("".join("file '"+p+"'\n" for p in parts))
        final=work/"final.mp4"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-f","concat","-safe","1","-i",str(listing),"-c","copy","-movflags","+faststart",str(final)],check=True,timeout=900,capture_output=True)
        subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(final),"-f","null","-"],check=True,timeout=900,capture_output=True)
        final.replace(output)
    return {"file":str(output),"scene_count":len(parts),"publication_ready":False}
