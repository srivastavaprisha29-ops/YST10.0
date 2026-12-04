"""Public IMF WEO series and conservative evidence-linked calculations."""
import re
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from statistics_evidence import fetch, fingerprint

def imf(country,indicator,start,end,fetcher=fetch):
    if not isinstance(country,str) or not re.fullmatch("[A-Z]{3}",country) or not isinstance(indicator,str) or not re.fullmatch("[A-Z0-9_]{1,40}",indicator):
        raise ValueError("Invalid IMF identifiers")
    if type(start) is not int or type(end) is not int or not 1980<=start<=end<=2100: raise ValueError("Invalid years")
    url=f"https://www.imf.org/external/datamapper/api/v1/{indicator}/{country}"
    raw=fetcher(url)
    values=raw["values"][indicator][country]
    rows=[]
    for year in range(start,end+1):
        v=values.get(str(year))
        if v is not None:
            if isinstance(v,bool) or not isinstance(v,(int,float,Decimal)): raise ValueError("Invalid observation")
            v=Decimal(str(v))
            if not v.is_finite(): raise ValueError("Nonfinite observation")
            v=str(v)
        rows.append({"year":year,"value":v,"unit":None,"estimate_status":"unknown"})
    result={"provider":"IMF","dataset":"DataMapper","country":country,"indicator":indicator,"source_url":url,"retrieved_at":datetime.now(timezone.utc).isoformat(),"observations":rows,"publication_ready":False}
    result["sha256"]=fingerprint(result)
    return result

def checked(series):
    if fingerprint(series)!=series.get("sha256"): raise ValueError("Digest mismatch")
    rows=series["observations"]
    years=[r["year"] for r in rows]
    if not years or any(type(y) is not int for y in years) or years!=sorted(set(years)): raise ValueError("Invalid years")
    return {r["year"]:None if r["value"] is None else Decimal(r["value"]) for r in rows}

def calculate(series,operation,start,end):
    rows=checked(series)
    if type(start) is not int or type(end) is not int or not 0<=end-start<=150: raise ValueError("Invalid interval")
    values=[rows.get(y) for y in range(start,end+1)]
    if any(v is None or not v.is_finite() for v in values): raise ValueError("Missing or invalid observations")
    a,b=values[0],values[-1]
    with localcontext() as ctx:
        ctx.prec=34
        if operation=="mean": result=sum(values)/len(values)
        elif operation=="difference": result=b-a
        elif operation=="percent_change" and a>0: result=(b-a)/a*100
        elif operation=="cagr" and a>0 and b>0 and end>start: result=((b/a)**(Decimal(1)/(end-start))-1)*100
        else: raise ValueError("Unsupported calculation or domain")
    return {"operation":operation,"value":str(result),"start":start,"end":end,"source_sha256":series["sha256"],"source_url":series["source_url"],"unit_verified":False,"publication_ready":False}

def discrepancies(a,b,*,metric_mapping,relative_tolerance="0.01"):
    left,right=checked(a),checked(b)
    if not isinstance(metric_mapping,dict) or metric_mapping.get("left")!=a["indicator"] or metric_mapping.get("right")!=b["indicator"] or not metric_mapping.get("unit") or not metric_mapping.get("review_evidence") or a["country"]!=b["country"]: raise ValueError("Explicit comparable metric mapping required")
    tolerance=Decimal(relative_tolerance)
    if not tolerance.is_finite() or not 0<=tolerance<=1: raise ValueError("Invalid tolerance")
    results=[]
    for y in sorted(left.keys()&right.keys()):
        x,z=left[y],right[y]
        if x is None or z is None: status="missing";delta=None
        else:
            if not x.is_finite() or not z.is_finite(): raise ValueError("Nonfinite observation")
            scale=max(abs(x),abs(z))
            delta=abs(x-z)/scale if scale else Decimal(0)
            status="discrepancy" if delta>tolerance else "within_tolerance"
        results.append({"year":y,"status":status,"relative_difference":None if delta is None else str(delta)})
    return {"comparisons":results,"source_hashes":[a["sha256"],b["sha256"]],"mapping":metric_mapping,"comparability_verified":False,"publication_ready":False}
