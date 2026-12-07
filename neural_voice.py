"""Explicitly configured local Piper adapter; no automatic downloads."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

def digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def pronunciation(text,replacements):
    if len(replacements)>100: raise ValueError("Too many replacements")
    for word,value in replacements.items():
        if not isinstance(word,str) or not isinstance(value,str) or not word.strip() or len(word)>100 or len(value)>200: raise ValueError("Invalid pronunciation")
    if not replacements:return text
    pattern=r"(?<!\w)(?:"+"|".join(re.escape(k) for k in sorted(replacements,key=len,reverse=True))+r")(?!\w)"
    return re.sub(pattern,lambda m:replacements[m.group()],text)

class Piper:
    def __init__(self,model,config,model_sha256,config_sha256,executable="piper",replacements=None):
        self.model=Path(model).resolve(strict=True);self.config=Path(config).resolve(strict=True)
        if digest(self.model)!=model_sha256 or digest(self.config)!=config_sha256: raise ValueError("Voice asset digest mismatch")
        self.executable=executable;self.replacements=dict(replacements or {})
        self.model_sha256=model_sha256;self.config_sha256=config_sha256
    def __call__(self,text,output,voice,speed):
        if voice!="piper": raise ValueError("Configured Piper voice requires voice=piper")
        if digest(self.model)!=self.model_sha256 or digest(self.config)!=self.config_sha256: raise ValueError("Voice assets changed")
        subprocess.run([self.executable,"--model",str(self.model),"--config",str(self.config),"--output_file",str(output),"--length_scale",str(150/speed)],input=pronunciation(text,self.replacements),text=True,check=True,timeout=180,capture_output=True)

def configured(env=None):
    import os
    env=os.environ if env is None else env
    path=env.get("YST_VOICE_CONFIG")
    if not path:return None
    data=json.loads(Path(path).read_text())
    if data.get("approved") is not True:raise ValueError("Voice configuration not approved")
    return Piper(data["model"],data["config"],data["model_sha256"],data["config_sha256"],executable=data.get("executable","piper"),replacements=data.get("replacements"))
