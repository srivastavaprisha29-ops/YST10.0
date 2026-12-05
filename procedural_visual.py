"""Deterministic procedural charts, diagrams and decorative particles."""
import math
import random
import subprocess
from PIL import Image, ImageDraw, ImageFont

PALETTE=("#60a5fa","#34d399","#fbbf24","#f472b6","#a78bfa","#fb923c")

def frame(spec,width,height,progress):
    if not 320<=width<=3840 or not 180<=height<=2160 or not 0<=progress<=1:
        raise ValueError("Invalid canvas or progress")
    im=Image.new("RGB",(width,height),"#101827")
    d=ImageDraw.Draw(im)
    font=ImageFont.load_default(size=max(12,height//28))
    title=spec.get("title","")
    if not isinstance(title,str) or len(title)>100: raise ValueError("Invalid title")
    d.text((width*.06,height*.05),title,font=font,fill="white")
    p=progress*progress*(3-2*progress)
    kind=spec["kind"]
    if kind in ("bar","line","pie"):
        values=spec["values"]
        labels=spec["labels"]
        if not isinstance(values,list) or not 1<=len(values)<=12 or len(labels)!=len(values) or any(type(v) not in (int,float) or not math.isfinite(v) or v<0 or v>1e12 for v in values) or max(values)<=0:
            raise ValueError("Expected finite nonnegative chart data")
        if any(not isinstance(s,str) or len(s)>24 for s in labels): raise ValueError("Invalid labels")
        if kind=="pie":
            radius=height*.28
            cx,cy=width*.29,height*.55
            start=-90
            for i,(v,label) in enumerate(zip(values,labels)):
                angle=360*v/sum(values)
                if angle*p>0: d.pieslice((cx-radius,cy-radius,cx+radius,cy+radius),start,start+angle*p,fill=PALETTE[i%6])
                start+=angle
                d.text((width*.59,height*.19+i*height*.06),f"{label}: {v:g}",font=font,fill=PALETTE[i%6])
        else:
            left,right,top,bottom=width*.13,width*.94,height*.23,height*.78
            d.line((left,top,left,bottom,right,bottom),fill="#94a3b8",width=2)
            for tick in range(5):
                y=bottom-(bottom-top)*tick/4
                d.text((width*.01,y),f"{max(values)*tick/4:.3g}",font=font,fill="white",anchor="lm")
            step=(right-left)/len(values)
            points=[]
            for i,(v,label) in enumerate(zip(values,labels)):
                x=left+(i+.5)*step
                y=bottom-(bottom-top)*v/max(values)*p
                if kind=="bar": d.rectangle((x-step*.3,y,x+step*.3,bottom),fill=PALETTE[i%6])
                else: points.append((x,y))
                d.text((x,bottom+8),label,font=font,fill="white",anchor="mt")
            if len(points)>1: d.line(points,fill=PALETTE[0],width=4)
            for x,y in points: d.ellipse((x-4,y-4,x+4,y+4),fill=PALETTE[0])
    elif kind=="flow":
        nodes=spec["nodes"]
        if not isinstance(nodes,list) or not 2<=len(nodes)<=6 or any(not isinstance(n,str) or not n.strip() or len(n)>24 for n in nodes): raise ValueError("Invalid nodes")
        step=width*.88/len(nodes)
        y=height*.55
        for i,n in enumerate(nodes):
            if p*len(nodes)<i: break
            x=width*.06+i*step
            d.rounded_rectangle((x,y-height*.1,x+step*.8,y+height*.1),radius=8,fill=PALETTE[i%6])
            d.text((x+step*.4,y),n,font=font,fill="#101827",anchor="mm")
            if i and p*len(nodes)>=i:
                d.line((x-step*.2,y,x,y),fill="white",width=3)
                d.polygon([(x,y),(x-8,y-5),(x-8,y+5)],fill="white")
    elif kind=="particles":
        rng=random.Random(spec.get("seed",0))
        for i in range(80):
            x=(rng.random()*width+p*width*rng.uniform(.02,.2))%width
            y=(rng.random()*height-p*height*rng.uniform(.02,.2))%height
            radius=rng.randint(2,6)
            d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=PALETTE[i%6])
    else: raise ValueError("Unsupported procedural visual")
    return im

def transition(a,b,progress,kind="crossfade"):
    if a.size!=b.size or not 0<=progress<=1: raise ValueError("Invalid transition")
    a,b=a.convert("RGB"),b.convert("RGB")
    if kind=="crossfade": return Image.blend(a,b,progress)
    if kind=="slide":
        w,h=a.size
        x=round(w*progress)
        out=Image.new("RGB",a.size)
        out.paste(a,(-x,0));out.paste(b,(w-x,0))
        return out
    raise ValueError("Unsupported transition")

def render(spec,output,seconds=3,fps=24,width=1280,height=720):
    if type(seconds) not in (int,float) or not math.isfinite(seconds) or not 0<seconds<=120 or type(fps) is not int or not 1<=fps<=60 or width%2 or height%2 or round(seconds*fps)<1: raise ValueError("Invalid timing or dimensions")
    frame(spec,width,height,0)
    count=round(seconds*fps)
    cmd=["ffmpeg","-v","error","-n","-f","rawvideo","-pix_fmt","rgb24","-s",f"{width}x{height}","-r",str(fps),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p",str(output)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        try:
            for i in range(count): proc.stdin.write(frame(spec,width,height,i/max(1,count-1)).tobytes())
            proc.stdin.close()
            if proc.wait()!=0: raise RuntimeError("FFmpeg failed")
        except BaseException:
            proc.kill();proc.wait();raise
    return output
