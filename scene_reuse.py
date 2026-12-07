import hashlib,json,shutil
from pathlib import Path

def digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""):h.update(chunk)
    return h.hexdigest()

def key(scene,direction,aesthetic,index,count,duration,config_hash):
    return hashlib.sha256(json.dumps([scene,direction,aesthetic,index,count,duration,config_hash],sort_keys=True,allow_nan=False).encode()).hexdigest()

def reuse(root,index,expected,target):
    if root is None:return None
    root=Path(root).resolve()
    try:
        manifest=json.loads((root/"scene-assets.json").read_text())
        row=manifest[str(index)]
        source=(root/f"visual-{index}.mp4").resolve()
        if not source.is_relative_to(root) or row["key"]!=expected or digest(source)!=row["sha256"]:return None
        shutil.copyfile(source,target)
        if digest(target)!=row["sha256"]:raise ValueError("Copied asset integrity mismatch")
        return row
    except (OSError,ValueError,KeyError,TypeError):
        Path(target).unlink(missing_ok=True)
        return None
