import json,os,hashlib,tempfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from video_providers import ComfyLocal

def render(text,prompt,target,layout="left",ai=False,client=None):
    if not text.strip() or len(text)>100 or layout not in ("left","center"):raise ValueError("Invalid thumbnail settings")
    target=Path(target)
    source_hash=None
    if ai:
        config=json.loads(Path(os.environ["YST_VISUAL_CONFIG"]).read_text())
        if config.get("approved") is not True or config.get("mode")!="image":raise ValueError("Approved image workflow required")
        graph=config["workflow"];node=config["prompt_node"];field=config.get("prompt_field","text")
        client=client or ComfyLocal()
        job=client.submit(graph,[(node,field,("Wide thumbnail background, no lettering. "+prompt)[:2000])],operator_approved=True)
        entries=[e for o in client.wait(job).values() for e in o.get("images",[]) if Path(e.get("filename","")).suffix.lower() in (".png",".jpg",".jpeg",".webp")]
        if len(entries)!=1:raise ValueError("Expected one generated image")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/("background"+Path(entries[0]["filename"]).suffix.lower())
            client.download_image(entries[0],p)
            source_hash=hashlib.sha256(p.read_bytes()).hexdigest()
            with Image.open(p) as im:background=ImageOps.fit(im.convert("RGB"),(1280,720))
    else:
        background=Image.new("RGB",(1280,720),(24,31,51))
        d=ImageDraw.Draw(background);d.ellipse((750,-160,1550,640),fill=(62,82,120))
    background=Image.blend(background,Image.new("RGB",background.size),0.45)
    d=ImageDraw.Draw(background)
    for size in range(100,19,-4):
        font=ImageFont.load_default(size=size)
        lines=[]
        for word in text.split():
            if lines and d.textlength(lines[-1]+" "+word,font=font)<=1120:lines[-1]+=" "+word
            else:lines.append(word)
        label="\n".join(lines)
        bounds=d.multiline_textbbox((0,0),label,font=font,spacing=12,stroke_width=2)
        if bounds[2]-bounds[0]<=1120 and bounds[3]-bounds[1]<=580:break
    else:raise ValueError("Thumbnail text does not fit")
    x=80 if layout=="left" else (1280-(bounds[2]-bounds[0]))/2
    y=(720-(bounds[3]-bounds[1]))/2-bounds[1]
    d.multiline_text((x,y),label,font=font,fill="white",stroke_width=2,stroke_fill="black",spacing=12,align=layout)
    for quality in (92,80,65,45):
        background.save(target,"JPEG",quality=quality,optimize=True)
        if target.stat().st_size<=2_000_000:break
    else:raise ValueError("Thumbnail exceeds size limit")
    return {"width":1280,"height":720,"bytes":target.stat().st_size,"ai_background":ai,"source_sha256":source_hash,"publication_ready":False}
