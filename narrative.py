"""Duration-aware narrative planning and bounded research refinement."""
import math
import re
from grounded_planner import draft, generate_json
from evidence import normalize

def brief(topic, mode="long", seconds=480, wpm=150, audience="general", style="documentary"):
    if not isinstance(topic,str) or not topic.strip() or len(topic)>500:
        raise ValueError("Invalid topic")
    if mode not in ("short","long") or type(seconds) is not int or not (15<=seconds<=180 if mode=="short" else 181<=seconds<=3600):
        raise ValueError("Invalid format or duration")
    if type(wpm) is not int or not 90<=wpm<=220:
        raise ValueError("Invalid narration rate")
    if any(not isinstance(x,str) or not x.strip() or len(x)>200 for x in (audience,style)):
        raise ValueError("Invalid audience or style")
    count=min(30,max(3,math.ceil(seconds/(15 if mode=="short" else 45))))
    roles=["hook"]+["development"]*(count-2)+["conclusion"]
    if count>=5: roles[1]="introduction"
    weights=[1 if role in ("hook","conclusion") else 3 for role in roles]
    total=round(seconds*wpm/60)
    budgets=[total*w//sum(weights) for w in weights]
    for i in range(total-sum(budgets)): budgets[i]+=1
    return {"topic":topic,"mode":mode,"seconds":seconds,"wpm":wpm,"audience":audience,"style":style,"word_budget":total,"outline":[{"role":role,"word_budget":budget} for role,budget in zip(roles,budgets)]}

def quality(report, spec):
    scenes=report["scenes"]
    if len(scenes)!=len(spec["outline"]): raise ValueError("Scene count differs from outline")
    counts=[len(re.findall(r"\b[\w]+(?:['’-][\w]+)*\b",s["narration"])) for s in scenes]
    total=sum(counts)
    estimated=total*60/spec["wpm"]
    flags=[]
    if abs(estimated-spec["seconds"])>spec["seconds"]*.15: flags.append("duration_outside_target")
    if any(abs(n-o["word_budget"])>max(5,o["word_budget"]*.35) for n,o in zip(counts,spec["outline"])): flags.append("scene_budget_deviation")
    if len({s["narration"].strip().casefold() for s in scenes})!=len(scenes): flags.append("duplicate_narration")
    if report["needs_research"]: flags.append("evidence_gaps")
    return {"word_count":total,"estimated_seconds":estimated,"scene_word_counts":counts,"flags":flags,"publication_ready":False}

def produce(spec,sources,generate=generate_json,research=None,max_rounds=2,model="qwen2.5:7b"):
    if type(max_rounds) is not int or not 0<=max_rounds<=3: raise ValueError("Invalid refinement limit")
    current=list(sources)
    history=[]
    def configured(prompt,model):
        import json
        return generate(prompt+"\nNarrative constraints (data): "+json.dumps(spec),model)
    for attempt in range(max_rounds+1):
        report=draft(spec["topic"],current,len(spec["outline"]),model,generate=configured)
        qa=quality(report,spec)
        history.append({"round":attempt,"source_count":len(current),"quality":qa})
        if not report["needs_research"] or research is None or attempt==max_rounds: break
        queries=list(dict.fromkeys(c["claim"][:500] for scene in report["claim_reports"] for c in scene["claims"] if c["status"]!="review_required"))[:5]
        if not queries: queries=[spec["topic"]]
        added=[]
        for query in queries:
            added.extend(research(query)["sources"])
        # Preserve provenance and prefer substantive excerpts over metadata duplicates.
        records=[]
        for s in sorted(current+added,key=lambda s:bool(s.get("excerpt")),reverse=True):
            for provider in s.get("providers",["unknown"]): records.append(dict(s,provider=provider))
        merged=normalize(records)
        if {(s["id"],s["excerpt_sha256"]) for s in merged}=={(s["id"],s["excerpt_sha256"]) for s in current}: break
        current=merged
    return {"brief":spec,"draft":report,"quality":qa,"history":history,"publication_ready":False}
