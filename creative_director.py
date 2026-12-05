"""Creative proposals, not verified factual evidence."""
import json
from grounded_planner import generate_json

def direct(topic,seconds,aesthetic,instructions,script="",model="qwen2.5:7b",generate=generate_json):
    count=min(12,max(3,round(seconds/20)))
    prompt="Act as a video creative director. Return JSON with title, hook, and scenes (exactly "+str(count)+"). Each scene has purpose, visual_prompt, camera, and narration. Respect the supplied script: if present, do not rewrite it; leave scene narration empty and propose visuals only. Do not invent factual statistics. All proposals require review. Input: "+json.dumps({"topic":topic,"duration_seconds":seconds,"aesthetic":aesthetic,"instructions":instructions,"script":script})
    data=generate(prompt,model)
    def checked(value,limit,empty=False):
        if not isinstance(value,str) or len(value)>limit or (not empty and not value.strip()):
            raise ValueError("Invalid creative plan field")
        return value.strip()
    if not isinstance(data,dict) or not isinstance(data.get("scenes"),list) or len(data["scenes"])!=count:
        raise ValueError("Invalid creative scene count")
    scenes=[]
    for row in data["scenes"]:
        if not isinstance(row,dict):raise ValueError("Invalid creative scene")
        scenes.append({key:checked(row.get(key),limit,empty=key=="narration" and bool(script)) for key,limit in (("purpose",300),("visual_prompt",1500),("camera",200),("narration",3000))})
        if script:scenes[-1]["narration"]=""
    return {"title":checked(data.get("title"),200),"hook":checked(data.get("hook"),500),"scenes":scenes,"aesthetic":aesthetic,"publication_ready":False,"factual_review_required":True}
