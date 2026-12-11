"""Read-only local readiness report; no downloads or secret values."""
import json,os,platform,shutil,urllib.request
from pathlib import Path
from media_readiness import report as media_report
def report(model="qwen2.5:7b",fetch=None):
    def local(url):
        with urllib.request.urlopen(url,timeout=5) as response:
            return json.loads(response.read(2000000))
    fetch=fetch or local
    tools={name:bool(shutil.which(name)) for name in ("ffmpeg","ffprobe","espeak-ng")}
    try:
        models=[m["name"] for m in fetch("http://127.0.0.1:11434/api/tags")["models"]]
        ollama=True
    except (OSError,ValueError,KeyError,TypeError):
        models=[];ollama=False
    return {"platform":platform.system(),"architecture":platform.machine(),"tools":tools,"ollama_reachable":ollama,"requested_model":model,"model_available":model in models,"research_agent_configured":bool(os.getenv("YST_USER_AGENT","").strip()),"visual_config_present":bool(os.getenv("YST_VISUAL_CONFIG")),"free_storage_bytes":shutil.disk_usage(Path.cwd()).free,"media_readiness":media_report(),"publication_ready":False}
if __name__=="__main__":
    print(json.dumps(report(),indent=2))
