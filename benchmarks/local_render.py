"""Run the local demo and report measured wall time and media properties."""
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import render
from production_manifest import load_manifest
from render_acceptance import inspect

def main():
    output=ROOT/"output"/"benchmark.mp4"
    scenes=load_manifest(ROOT/"examples"/"production-manifest.json")["scenes"]
    start=time.perf_counter()
    render(scenes,output)
    elapsed=time.perf_counter()-start
    report=inspect(output,len(scenes))
    report.update({"wall_seconds":elapsed,"render_time_multiplier":elapsed/report["duration_seconds"],"bytes":output.stat().st_size,"python":platform.python_version(),"platform":platform.platform(),"ffmpeg":subprocess.check_output(["ffmpeg","-version"],text=True).splitlines()[0],"espeak":subprocess.check_output(["espeak-ng","--version"],text=True).splitlines()[0]})
    (output.parent/"benchmark.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
