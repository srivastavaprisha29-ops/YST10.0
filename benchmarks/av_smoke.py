import sys
import tempfile
import subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audio_pipeline import render
from av_timeline import plan,assemble
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);scenes=[{"narration":"A synchronized video test."},{"narration":"The second scene."}]
        report=render(scenes,root/"audio")
        plan(report,scenes)
        clip=root/"visual.mp4"
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=blue:s=320x180:r=24","-t","1","-c:v","libx264",str(clip)],check=True)
        out=root/"video.mp4"
        assemble(report,root/"audio",[clip,clip],out)
        duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(out)]))
        assert abs(duration-report["duration_seconds"])<0.3,(duration,report["duration_seconds"])
