"""Keyless research adapters and deterministic evidence normalization."""
import hashlib
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone

def fetch_json(url, agent):
    if not agent or not agent.strip():
        raise ValueError("A descriptive user agent is required")
    req=urllib.request.Request(url,headers={"User-Agent":agent,"Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=25) as response:
        raw=response.read(4_000_001)
    if len(raw)>4_000_000:
        raise ValueError("Research response exceeds limit")
    return json.loads(raw)

def crossref(topic,limit,agent,fetch=fetch_json):
    url="https://api.crossref.org/works?"+urllib.parse.urlencode({"query":topic,"rows":limit})
    result=[]
    for item in fetch(url,agent).get("message",{}).get("items",[]):
        doi=item.get("DOI")
        titles=item.get("title") or []
        if not isinstance(doi,str) or not titles:
            continue
        result.append({"title":titles[0],"url":"https://doi.org/"+doi.lower(),"source_type":"scholarly_metadata","publisher":item.get("publisher") or "unknown","excerpt":"","provider":"crossref","evidence_scope":"metadata_only"})
    return result

def openalex(topic,limit,agent,fetch=fetch_json):
    url="https://api.openalex.org/works?"+urllib.parse.urlencode({"search":topic,"per-page":limit})
    result=[]
    for item in fetch(url,agent).get("results",[]):
        if not item.get("display_name") or not item.get("id"):
            continue
        result.append({"title":item["display_name"],"url":item.get("doi") or item["id"],"source_type":"scholarly_metadata","publisher":"unknown","excerpt":"","provider":"openalex","evidence_scope":"metadata_only","published_date":item.get("publication_date")})
    return result

def normalize(records):
    result={}
    for record in records:
        url=record.get("url","")
        title=record.get("title","")
        if not isinstance(url,str) or not isinstance(title,str) or not title.strip():
            raise ValueError("Invalid source identity")
        parsed=urllib.parse.urlsplit(url)
        if parsed.scheme not in ("http","https") or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("Invalid source URL")
        key=urllib.parse.urlunsplit((parsed.scheme.lower(),parsed.netloc.lower(),parsed.path.rstrip("/"),parsed.query,""))
        if parsed.hostname.lower() in ("doi.org","dx.doi.org"):
            key="https://doi.org/"+parsed.path.strip("/").lower()
        provider=record.get("provider","unknown")
        if key in result:
            providers=sorted(set(result[key]["providers"]+[provider]))
            if result[key]["excerpt"].strip() or not record.get("excerpt","").strip():
                result[key]["providers"]=providers
                continue
        else:providers=[provider]
        excerpt=record.get("excerpt","")
        if not isinstance(excerpt,str):
            raise ValueError("Invalid excerpt")
        result[key]={"id":hashlib.sha256(key.encode()).hexdigest()[:24],"url":key,"title":title,"excerpt":excerpt,"source_type":record.get("source_type","unknown"),"publisher":record.get("publisher","unknown"),"providers":providers,"evidence_scope":record.get("evidence_scope","excerpt" if excerpt else "metadata_only"),"review_status":"unverified","retrieved_at":datetime.now(timezone.utc).isoformat(),"excerpt_sha256":hashlib.sha256(excerpt.encode()).hexdigest(),"revision":record.get("revision"),"published_date":record.get("published_date")}
    return list(result.values())

def discover(topic,limit,agent,adapters=None):
    if not isinstance(topic,str) or not topic.strip() or len(topic)>500 or type(limit) is not int or not 1<=limit<=10:
        raise ValueError("Invalid topic or limit")
    if adapters is None:
        from research import discover as wiki
        adapters={"wikipedia":lambda t,l,a:[dict(x,provider="wikipedia") for x in wiki(t,l)],"crossref":crossref,"openalex":openalex}
    records,errors=[],{}
    for name,adapter in adapters.items():
        try:
            records.extend(normalize(adapter(topic,limit,agent)))
        except (OSError,ValueError,RuntimeError,KeyError,TypeError) as exc:
            errors[name]=type(exc).__name__
    # Preserve provider provenance while deduplicating across adapters.
    combined=[]
    for row in records:
        for provider in row["providers"]:
            combined.append(dict(row,provider=provider))
    sources=normalize(combined)
    return {"topic":topic,"sources":sources,"provider_errors":errors,"complete":not errors and bool(sources)}
