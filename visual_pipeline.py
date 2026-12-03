"""Local visual shot rendering with verified asset inputs and cache integrity."""
import hashlib
import json
import tempfile
from pathlib import Path
from production_manifest import validate_manifest
from asset_integrity import verify_assets
from storyboard import digest

def file_hash(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def render_shots(bundle,root,mapping,output,fps=24,width=1280,height=720,renderer=None):
    if type(fps) is not int or not 1<=fps<=60 or any(type(x) is not int or x<2 or x%2 for x in (width,height)) or width>3840 or height>2160:
        raise ValueError("Invalid canvas")
    manifest=validate_manifest(bundle["manifest"])
    verify_assets(manifest,root,mapping)
    assets={a["id"]:a for a in manifest["assets"]}
    requests={x["shot_id"]:x for x in bundle["asset_requests"]}
    jobs=[]
    for scene in manifest["scenes"]:
        for shot in scene["shots"]:
            refs=shot["asset_ids"]
            if len(refs)!=1 or assets[refs[0]]["kind"]!="image":
                raise ValueError("Local still route requires exactly one approved image per shot")
            request=requests.get(shot["id"],{})
            motion={"slow_push":"zoom","pan":"pan","hold":"hold"}.get(request.get("camera"))
            if motion is None or request.get("transition")!="cut":
                raise ValueError("Unsupported camera or transition")
            duration=shot["end_seconds"]-shot["start_seconds"]
            if not 0<duration<=600 or round(duration*fps)<1: raise ValueError("Invalid shot duration")
            jobs.append((shot,refs[0],motion,duration))
    if not jobs: raise ValueError("No shots")
    if renderer is None:
        from animation_render import render as renderer
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    results=[]
    for shot,aid,motion,duration in jobs:
        source=Path(root)/mapping[aid]
        key=digest({"version":1,"asset":assets[aid]["sha256"],"duration":duration,"fps":fps,"width":width,"height":height,"motion":motion})
        target=output/(key+".mp4")
        meta=output/(key+".json")
        cached=False
        if target.is_file() and meta.is_file():
            try: cached=json.loads(meta.read_text())["sha256"]==file_hash(target) and target.stat().st_size>0
            except (ValueError,KeyError,OSError): pass
        if not cached:
            with tempfile.TemporaryDirectory(dir=output) as tmp:
                clip=Path(tmp)/"clip.mp4"
                renderer(source,clip,seconds=duration,fps=fps,width=width,height=height,motion=motion)
                if not clip.is_file() or not clip.stat().st_size: raise ValueError("Missing rendered clip")
                sha=file_hash(clip)
                clip.replace(target)
                meta.write_text(json.dumps({"sha256":sha}))
        results.append({"shot_id":shot["id"],"asset_id":aid,"route":"local_still_animation","file":target.name,"sha256":file_hash(target),"cache_hit":cached,"duration_seconds":duration})
    return {"clips":results,"publication_ready":False}
