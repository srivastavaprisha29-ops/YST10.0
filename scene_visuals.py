"""Opt-in trusted local video generation; no remote spending or automatic downloads."""
import hashlib
import json
import os
from pathlib import Path
from video_providers import ComfyLocal,Provider,select

def configured(env=None,client=None):
    env=os.environ if env is None else env
    path=env.get("YST_VISUAL_CONFIG")
    if not path:return None
    config=json.loads(Path(path).read_text())
    if config.get("approved") is not True:raise ValueError("Visual workflow requires operator approval")
    graph=config["workflow"]
    node=config["prompt_node"]
    field=config.get("prompt_field","text")
    if not isinstance(graph[node]["inputs"][field],str):raise ValueError("Expected text prompt input")
    mode=config.get("mode","video")
    if mode not in ("image","video"):raise ValueError("Unsupported visual mode")
    provider=Provider("comfy-local",(mode,),("documentary",),config["max_seconds"],0,1,True)
    if type(provider.remaining_seconds) is not int or not 1<=provider.remaining_seconds<=3600:raise ValueError("Invalid local visual budget")
    client=client or ComfyLocal()
    remaining=provider.remaining_seconds
    def render(prompt,target,seconds):
        nonlocal remaining
        if not isinstance(prompt,str) or not prompt.strip() or len(prompt)>2000:raise ValueError("Invalid visual prompt")
        from dataclasses import replace
        select([replace(provider,remaining_seconds=remaining)],mode,"documentary",seconds,0)
        remaining-=seconds
        job=client.submit(graph,[(node,field,prompt)],operator_approved=True)
        outputs=client.wait(job)
        extensions=(".png",".jpg",".jpeg",".webp") if mode=="image" else (".mp4",".webm",".mov")
        entries=[entry for output in outputs.values() for key in ("videos","gifs","images") for entry in output.get(key,[]) if Path(entry.get("filename","")).suffix.lower() in extensions]
        if len(entries)!=1:raise ValueError("Expected exactly one visual output")
        if mode=="image":
            from animation_render import render as animate
            import tempfile
            with tempfile.TemporaryDirectory(dir=Path(target).parent) as tmp:
                still=Path(tmp)/("image"+Path(entries[0]["filename"]).suffix.lower())
                client.download_image(entries[0],still)
                source_sha256=hashlib.sha256(still.read_bytes()).hexdigest()
                animate(still,target,seconds=min(600,seconds),motion="zoom")
        else:
            client.download_video(entries[0],target)
            source_sha256=None
        digest=hashlib.sha256()
        with Path(target).open("rb") as stream:
            for chunk in iter(lambda:stream.read(1048576),b""):digest.update(chunk)
        return {"mode":mode,"source_sha256":source_sha256,"provider":"comfy-local","job_id":job,"prompt":prompt,"sha256":digest.hexdigest(),"workflow_sha256":hashlib.sha256(json.dumps(graph,sort_keys=True).encode()).hexdigest(),"rights_status":"unreviewed","publication_ready":False}
    return render
