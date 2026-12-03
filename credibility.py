"""Conservative evidence triage; not an automated truth or reputation score."""
from datetime import date
from urllib.parse import urlsplit
import hashlib

def assess_source(source, as_of):
    excerpt=source.get("excerpt","")
    scope=source.get("evidence_scope")
    intact=isinstance(excerpt,str) and hashlib.sha256(excerpt.encode()).hexdigest()==source.get("excerpt_sha256")
    published=source.get("published_date")
    age=None
    if published:
        try:
            age=(as_of-date.fromisoformat(published)).days
        except (ValueError,TypeError):
            pass
    flags=[]
    if not intact: flags.append("hash_mismatch")
    if scope!="excerpt" or not excerpt.strip(): flags.append("no_substantive_excerpt")
    if source.get("review_status")!="verified": flags.append("unreviewed")
    if age is None: flags.append("publication_date_unknown")
    elif age<0: flags.append("future_publication_date")
    return {"id":source["id"],"source_type":source.get("source_type","unknown"),"publisher":source.get("publisher","unknown"),"age_days":age,"flags":flags,"eligible_for_review":intact and scope=="excerpt" and bool(excerpt.strip()) and (age is None or age>=0)}

def assess_claim(claim,sources,as_of):
    if not isinstance(claim.get("text"),str) or not claim["text"].strip():
        raise ValueError("Claim text required")
    by_id={s["id"]:s for s in sources}
    if len(by_id)!=len(sources): raise ValueError("Duplicate source IDs")
    links=claim.get("evidence",[])
    if not isinstance(links,list): raise ValueError("Invalid evidence list")
    candidates=[]
    for link in links:
        source=by_id.get(link.get("source_id"))
        if source is None: raise ValueError("Unknown source ID")
        quote=link.get("quote")
        if not isinstance(quote,str) or not quote.strip(): raise ValueError("Evidence quotation required")
        stance=link.get("stance")
        if stance not in ("supports","contradicts","context"): raise ValueError("Invalid stance")
        assessment=assess_source(source,as_of)
        if assessment["eligible_for_review"] and quote in source["excerpt"]:
            candidates.append({"source_id":source["id"],"stance":stance,"host":urlsplit(source["url"]).hostname,"publisher":source.get("publisher","unknown")})
    support=[c for c in candidates if c["stance"]=="supports"]
    opposition=[c for c in candidates if c["stance"]=="contradicts"]
    hosts={c["host"] for c in support if c["host"]}
    return {"claim":claim["text"],"status":"conflicting_candidates" if support and opposition else "review_required" if support else "insufficient_evidence","candidates":candidates,"supporting_source_count":len({c["source_id"] for c in support}),"distinct_supporting_hosts":len(hosts),"independence_verified":False,"truth_verified":False}
