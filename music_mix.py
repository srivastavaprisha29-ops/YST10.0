"""Local licensed soundtrack mixing, without automatic asset acquisition."""
import os,json,subprocess
from pathlib import Path
from neural_voice import digest

def mix(source,target,level=0.15,env=None):
    env=os.environ if env is None else env
    config=env.get("YST_MUSIC_CONFIG")
    if not config:raise ValueError("Music requires YST_MUSIC_CONFIG")
    data=json.loads(Path(config).read_text())
    if data.get("approved") is not True or not str(data.get("license","")).strip():raise ValueError("Soundtrack approval and license required")
    track=Path(data["path"]).resolve(strict=True)
    if digest(track)!=data["sha256"]:raise ValueError("Soundtrack digest mismatch")
    if not 0.01<=level<=0.35:raise ValueError("Invalid music level")
    graph=f"[0:a]asplit=2[voice][key];[1:a]volume={level}[bed];[bed][key]sidechaincompress=threshold=0.025:ratio=8:attack=20:release=300[duck];[voice][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[out]"
    subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-i",str(source),"-stream_loop","-1","-i",str(track),"-filter_complex",graph,"-map","0:v:0","-map","[out]","-c:v","copy","-c:a","aac","-shortest",str(target)],check=True,timeout=900,capture_output=True)
    return {"sha256":data["sha256"],"license":data["license"],"level":level,"review_required":True}
