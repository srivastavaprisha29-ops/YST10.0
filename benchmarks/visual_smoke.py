"""Real FFmpeg visual regression with synthetic original artwork."""
import json
import subprocess
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image
from motion_graphics import render
from animation_render import render as still

def main():
    out=Path("output")
    out.mkdir(exist_ok=True)
    bg=Image.new("RGB",(320,180),"navy")
    bg.save(out/"visual-fixture.png")
    art=Image.new("RGBA",(40,40),"orange")
    spec={"seconds":1,"fps":12,"layers":[{"kind":"image","asset_id":"a","x":[[0,10],[1,200]],"y":[[0,50]]},{"kind":"text","text":"YST","x":[[0,10]],"opacity":[[0,0],[1,1]]}]}
    for name in ("layered-smoke.mp4","still-smoke.mp4"):
        (out/name).unlink(missing_ok=True)
    render(spec,bg,{"a":art},out/"layered-smoke.mp4")
    still(out/"visual-fixture.png",out/"still-smoke.mp4",seconds=1,fps=12,width=320,height=180,motion="zoom")
    for name in ("layered-smoke.mp4","still-smoke.mp4"):
        path=out/name
        info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(path)]))
        v=info["streams"][0]
        assert (v["codec_name"],v["width"],v["height"],int(v["nb_frames"]))==("h264",320,180,12)
        subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"],check=True)
if __name__=="__main__": main()
