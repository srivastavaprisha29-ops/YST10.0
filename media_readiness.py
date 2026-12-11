"""Non-generating readiness checks; never expose configuration contents."""
import os
import shutil
import json
import urllib.request
from neural_voice import configured as voice
from scene_visuals import configured as visuals

def report(env=None,fetch=None):
    env=os.environ if env is None else env
    def probe():
        with urllib.request.urlopen("http://127.0.0.1:8188/system_stats",timeout=3) as response:
            return json.loads(response.read(1048576))
    fetch=fetch or probe
    result={}
    for name,key,loader in (("voice","YST_VOICE_CONFIG",voice),("visual","YST_VISUAL_CONFIG",visuals)):
        if not env.get(key):
            result[name]={"status":"not_configured"}
            continue
        try:
            adapter=loader(env)
            if name=="voice" and not shutil.which(adapter.executable):
                result[name]={"status":"executable_missing"}
            elif name=="visual":
                stats=fetch()
                if not isinstance(stats,dict) or "system" not in stats:raise ValueError("Unexpected service response")
                result[name]={"status":"configured_service_reachable"}
            else:result[name]={"status":"configured_assets_verified"}
        except (OSError,ValueError,KeyError,TypeError,AttributeError):
            result[name]={"status":"configuration_or_service_error"}
    return {**result,"generation_verified":False}
