from grounded_planner import generate_json
from narrative import brief

def draft(topic,seconds,aesthetic,creative_brief,model="qwen2.5:7b",generate=generate_json):
    spec=brief(topic[:500],mode="short" if seconds<=180 else "long",seconds=seconds,style=aesthetic)
    import json
    prompt="Write explicitly fictional entertainment, not a factual documentary. Do not present invented statistics, real-world allegations or sources as facts. Return JSON with scenes, each containing narration. Use 1 to 100 scenes, each 1 to 120 words, no blank paragraphs within scenes. Aim for the requested duration. Creative brief: "+json.dumps({"topic":topic,"seconds":seconds,"aesthetic":aesthetic,"instructions":creative_brief,"spec":spec})
    result=generate(prompt,model)
    scenes=result.get("scenes")
    if not isinstance(scenes,list) or not 1<=len(scenes)<=100:raise ValueError("Invalid fictional scenes")
    import re
    texts=[]
    for scene in scenes:
        text=scene.get("narration") if isinstance(scene,dict) else None
        if not isinstance(text,str) or not 1<=len(text.split())<=120 or re.search(r"\n\s*\n",text):raise ValueError("Invalid fictional narration")
        texts.append(text.strip())
    words=sum(len(t.split()) for t in texts)
    return {"status":"fiction_review_required","script":"\n\n".join(texts),"sources":[],"series":{},"estimated_duration_seconds":words/150*60,"fictional":True,"publication_ready":False}
