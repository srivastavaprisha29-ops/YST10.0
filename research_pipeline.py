"""Coordinate local research, grounded drafting and conservative numeric auditing."""
from ai_tools import run
from evidence import discover
from narrative import brief,produce
from script_audit import propose
from grounded_planner import generate_json
from statistics_evidence import fingerprint
from correction import statistical_sources, improve

def execute(topic,seconds,agent,model="qwen2.5:7b",max_calls=6,investigator=run,drafter=produce,generate=generate_json,aesthetic="documentary",creative_brief="",stage=lambda s:None,discovery=discover):
    stage("research")
    try:
        investigation=investigator(topic,agent,model=model,max_calls=max_calls)
    except (OSError,ValueError,RuntimeError,KeyError,TypeError) as exc:
        investigation={"tool_results":[],"agent_error":type(exc).__name__}
    sources,series={},{}
    for record in investigation.get("tool_results",[]):
        if record.get("status")!="ok": continue
        result=record.get("result")
        if not isinstance(result,dict): continue
        if record.get("tool")=="research":
            for source in result.get("sources",[]):
                if source.get("id"): sources[source["id"]]=source
        elif record.get("tool")=="statistics":
            digest=result.get("sha256")
            if digest and fingerprint(result)==digest: series[digest]=result
    for source in statistical_sources(series):
        sources[source["id"]]=source
    recovery=None
    if not any(s.get("excerpt","").strip() for s in sources.values()):
        stage("direct evidence discovery")
        try:
            recovery=discovery(topic[:500],5,agent)
            for source in recovery.get("sources",[]):
                if source.get("id") and (source["id"] not in sources or source.get("excerpt")):sources[source["id"]]=source
        except (OSError,ValueError,RuntimeError,KeyError,TypeError) as exc:
            recovery={"provider_errors":{"discovery":type(exc).__name__}}
    output={"recovery":recovery,"investigation":investigation,"sources":list(sources.values()),"series":series,"publication_ready":False}
    if not any(s.get("excerpt","").strip() for s in sources.values()):
        return dict(output,status="needs_evidence")
    stage("writing")
    spec=brief(topic,mode="short" if seconds<=180 else "long",seconds=seconds,style=aesthetic)
    spec["creative_brief"]=creative_brief
    draft=drafter(spec,list(sources.values())[:100],model=model,max_rounds=0)
    script="\n\n".join(s["narration"] for s in draft["draft"]["scenes"])
    stage("numerical audit")
    from script_audit import audit
    try:
        report=propose(script,series,generate,model) if series else audit(script,[],{})
    except (ValueError,KeyError,TypeError,OSError,RuntimeError,ArithmeticError):
        report=audit(script,[],{})
        report["binding_error"]=True
    stage("correction review")
    correction=improve(script,report,series,generate,model)
    return dict(output,status="review_required",draft=draft,script=script,audit=report,correction=correction)
