"""Structural media metadata validation; does not establish legal rights."""
import math
import re

def text(value, name, limit=2000):
    if not isinstance(value,str) or not value.strip() or len(value)>limit:
        raise ValueError(f"Invalid {name}")
    return value

def validate_assets(assets):
    if not isinstance(assets,list) or len(assets)>10000:
        raise ValueError("Invalid asset list")
    result, ids = [], set()
    for asset in assets:
        if not isinstance(asset,dict):
            raise ValueError("Invalid asset")
        aid=text(asset.get("id"),"asset id",100)
        if aid in ids:
            raise ValueError("Duplicate asset id")
        ids.add(aid)
        kind=asset.get("kind")
        if kind not in ("image","video","audio","font","model"):
            raise ValueError("Invalid asset kind")
        provenance=asset.get("provenance")
        if not isinstance(provenance,dict):
            raise ValueError("Missing asset provenance")
        origin=provenance.get("origin")
        if origin not in ("original","licensed","generated","public_domain","unknown"):
            raise ValueError("Invalid origin")
        source=text(provenance.get("source"),"asset source")
        license_name=text(provenance.get("license"),"license")
        status=provenance.get("rights_status","unreviewed")
        if status not in ("unreviewed","approved","rejected"):
            raise ValueError("Invalid rights status")
        if status=="approved" and (origin=="unknown" or license_name.strip().lower() in ("unknown","unverified","none")):
            raise ValueError("Approved assets require declared rights")
        p={"origin":origin,"source":source,"license":license_name,"rights_status":status}
        if status=="approved":
            p["review_evidence"]=text(provenance.get("review_evidence"),"review evidence")
        item={"id":aid,"kind":kind,"provenance":p}
        if "sha256" in asset:
            digest=asset["sha256"]
            if not isinstance(digest,str) or not re.fullmatch("[0-9a-f]{64}",digest):
                raise ValueError("Invalid SHA256")
            item["sha256"]=digest
        result.append(item)
    return result

def validate_shots(shots, asset_ids, shot_ids, scene_duration=None):
    if not isinstance(shots,list) or len(shots)>1000:
        raise ValueError("Invalid shot list")
    result=[]
    end=0
    for shot in shots:
        if not isinstance(shot,dict):
            raise ValueError("Invalid shot")
        sid=text(shot.get("id"),"shot id",100)
        if sid in shot_ids:
            raise ValueError("Duplicate shot id")
        shot_ids.add(sid)
        start,stop=shot.get("start_seconds"),shot.get("end_seconds")
        if any(type(v) not in (int,float) or not math.isfinite(v) for v in (start,stop)):
            raise ValueError("Invalid shot time")
        if not 0<=start<stop<=3600 or start<end or (scene_duration is not None and stop>scene_duration):
            raise ValueError("Invalid or overlapping shot interval")
        refs=shot.get("asset_ids",[])
        if not isinstance(refs,list) or any(not isinstance(v,str) or v not in asset_ids for v in refs) or len(set(refs))!=len(refs):
            raise ValueError("Invalid shot asset references")
        result.append({"id":sid,"start_seconds":start,"end_seconds":stop,"asset_ids":list(refs),"visual_prompt":text(shot.get("visual_prompt"),"shot visual prompt")})
        end=stop
    return result
