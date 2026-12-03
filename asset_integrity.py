"""Verify explicitly mapped local assets before future media rendering."""
import hashlib
from pathlib import Path

def verify_assets(manifest, root, mapping):
    root=Path(root).resolve(strict=True)
    if not root.is_dir() or not isinstance(mapping,dict):
        raise ValueError("Expected asset directory and mapping object")
    assets={a["id"]:a for a in manifest["assets"]}
    if set(mapping)-set(assets):
        raise ValueError("Unknown asset mapping")
    required={aid for scene in manifest["scenes"] for shot in scene["shots"] for aid in shot["asset_ids"]}
    results=[]
    for aid in sorted(required):
        asset=assets[aid]
        if asset["provenance"]["rights_status"]!="approved":
            raise ValueError(f"Asset {aid} lacks recorded approval")
        if aid not in mapping or "sha256" not in asset:
            raise ValueError(f"Asset {aid} lacks path or expected hash")
        name=mapping[aid]
        if not isinstance(name,str) or not name or Path(name).is_absolute():
            raise ValueError("Expected relative asset path")
        path=(root/name).resolve(strict=True)
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("Asset must be a file inside asset root")
        digest=hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b""):
                digest.update(chunk)
        if digest.hexdigest()!=asset["sha256"]:
            raise ValueError(f"Asset {aid} hash mismatch")
        results.append({"id":aid,"sha256":digest.hexdigest()})
    return {"verified":results,"count":len(results)}
