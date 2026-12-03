"""Report local runtime capabilities without network or provider calls."""
import json
import platform
import shutil
import subprocess
import sys

def inspect():
    report={"python":platform.python_version(),"platform":platform.platform(),"tools":{}}
    for tool in ("ffmpeg","ffprobe","espeak-ng"):
        path=shutil.which(tool)
        entry={"available":False}
        if path:
            try:
                proc=subprocess.run([path,"--version" if tool=="espeak-ng" else "-version"],capture_output=True,text=True,timeout=15)
                entry={"available":proc.returncode==0,"version":(proc.stdout or proc.stderr).splitlines()[0] if (proc.stdout or proc.stderr) else ""}
            except (OSError,subprocess.TimeoutExpired):
                pass
        report["tools"][tool]=entry
    report["ready"]=sys.version_info>=(3,10) and all(v["available"] for v in report["tools"].values())
    return report

if __name__=="__main__":
    report=inspect()
    print(json.dumps(report,indent=2))
    sys.exit(0 if report["ready"] else 1)
