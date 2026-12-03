"""Deterministic draft storyboard export; assets are requests, not acquired media."""
import hashlib
import json
import math
from production_manifest import validate_manifest
from narrative import quality

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()).hexdigest()

def export(report, project_id, parent_revision=None):
    spec=report["brief"]
    draft=report["draft"]
    qa=quality(draft,spec)
    if parent_revision is not None and (not isinstance(parent_revision,str) or len(parent_revision)!=64 or any(c not in "0123456789abcdef" for c in parent_revision)):
        raise ValueError("Invalid parent revision")
    index={s["index"] for s in draft["source_index"]}
    scenes,requests=[],[]
    for i,(scene,words) in enumerate(zip(draft["scenes"],qa["scene_word_counts"]),1):
        if any(ref not in index for ref in scene["source_ids"]):
            raise ValueError("Unknown bibliography reference")
        duration=round(max(1,words*60/spec["wpm"]),3)
        count=max(1,math.ceil(duration/6))
        sid=f"scene-{i:03d}"
        shots=[]
        for j in range(count):
            shot_id=f"{sid}-shot-{j+1:03d}"
            start=round(duration*j/count,3)
            end=round(duration*(j+1)/count,3)
            prompt=scene["visual_prompt"]
            shots.append({"id":shot_id,"start_seconds":start,"end_seconds":end,"asset_ids":[],"visual_prompt":prompt})
            requests.append({"shot_id":shot_id,"kind":"image","prompt":prompt,"camera":"slow_push" if j%2==0 else "hold","transition":"cut","status":"requested"})
        scenes.append(dict(scene,id=sid,duration_seconds=duration,shots=shots))
    manifest=validate_manifest({"schema_version":"1.0","project":{"id":project_id,"title":spec["topic"][:200]},"scenes":scenes,"assets":[]})
    bundle={"manifest":manifest,"asset_requests":requests,"source_index":draft["source_index"],"claim_reports":draft["claim_reports"],"quality":qa,"timing_basis":"estimated_words_per_minute","publication_ready":False,"parent_revision":parent_revision,"draft_sha256":digest(report)}
    bundle["revision"]=digest(bundle)
    return bundle
