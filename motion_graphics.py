"""Offline layered motion graphics using prepared artwork and explicit keyframes."""
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from layered_motion import compose
from motion_timeline import sample_keys

def keys(values, seconds, low, high):
    if not isinstance(values,list) or not values or len(values)>1000:
        raise ValueError("Invalid keyframes")
    for pair in values:
        if not isinstance(pair,(list,tuple)) or len(pair)!=2 or any(type(v) not in (int,float) or not math.isfinite(v) for v in pair):
            raise ValueError("Invalid keyframe")
        if not 0<=pair[0]<=seconds or not low<=pair[1]<=high:
            raise ValueError("Keyframe outside bounds")
    sample_keys(values,0)
    return values

def prepare(spec, background, artwork):
    seconds=spec["seconds"]
    fps=spec.get("fps",24)
    if type(seconds) not in (int,float) or not math.isfinite(seconds) or not 0<seconds<=120 or type(fps) is not int or not 1<=fps<=60 or round(seconds*fps)<1:
        raise ValueError("Invalid timing")
    w,h=background.size
    if not 2<=w<=3840 or not 2<=h<=2160 or w%2 or h%2:
        raise ValueError("Invalid canvas")
    layers=[]
    if len(spec["layers"])>64: raise ValueError("Too many layers")
    for row in spec["layers"]:
        kind=row["kind"]
        if kind=="image":
            art=artwork[row["asset_id"]].convert("RGBA")
        elif kind=="text":
            text=row["text"]
            if not isinstance(text,str) or not text.strip() or len(text)>200: raise ValueError("Invalid text")
            size=row.get("font_size",32)
            if type(size) is not int or not 8<=size<=160: raise ValueError("Invalid font size")
            font=ImageFont.load_default(size=size)
            box=font.getbbox(text)
            art=Image.new("RGBA",(max(1,box[2]-box[0]+8),max(1,box[3]-box[1]+8)))
            ImageDraw.Draw(art).text((4-box[0],4-box[1]),text,font=font,fill=row.get("color","white"))
        else: raise ValueError("Unsupported layer")
        if art.width>4096 or art.height>4096: raise ValueError("Layer too large")
        z=row.get("z",0)
        if type(z) is not int: raise ValueError("Invalid layer order")
        layer={"image":art,"z":z}
        for name,default,low,high in (("x",0,-8192,8192),("y",0,-8192,8192),("angle",0,-360,360),("opacity",1,0,1)):
            layer[name]=keys(row.get(name,[[0,default]]),seconds,low,high)
        layers.append(layer)
    return layers

def render(spec,background,artwork,output):
    layers=prepare(spec,background,artwork)
    fps=spec.get("fps",24)
    w,h=background.size
    output=Path(output)
    cmd=["ffmpeg","-v","error","-n","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r",str(fps),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p",str(output)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        try:
            for i in range(round(spec["seconds"]*fps)):
                proc.stdin.write(compose(background,layers,i/fps).convert("RGB").tobytes())
            proc.stdin.close()
            if proc.wait()!=0: raise RuntimeError("FFmpeg failed")
        except BaseException:
            proc.kill()
            proc.wait()
            raise
    return output
