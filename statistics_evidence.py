"""Retrieve structured World Bank observations; never infer missing values."""
import json
import math
import re
import urllib.request
from datetime import datetime,timezone
from decimal import Decimal
from urllib.parse import urlencode
import hashlib

def fetch(url):
    with urllib.request.urlopen(url,timeout=30) as response:
        raw=response.read(8_000_001)
    if len(raw)>8_000_000: raise ValueError("Response too large")
    return json.loads(raw,parse_float=Decimal)

def world_bank(country,indicator,start,end,fetcher=fetch):
    if not isinstance(country,str) or not re.fullmatch("[A-Z]{2,3}",country) or not isinstance(indicator,str) or not re.fullmatch("[A-Z0-9.]{1,80}",indicator):
        raise ValueError("Invalid country or indicator")
    if type(start) is not int or type(end) is not int or not 1960<=start<=end<=2100: raise ValueError("Invalid years")
    url=f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}?"+urlencode({"date":f"{start}:{end}","format":"json","per_page":200,"source":2})
    data=fetcher(url)
    if not isinstance(data,list) or len(data)!=2 or not isinstance(data[1],list) or int(data[0]["pages"])!=1:
        raise ValueError("Unexpected or incomplete provider response")
    rows={}
    for row in data[1]:
        year=int(row["date"])
        if not start<=year<=end or year in rows or row["indicator"]["id"]!=indicator or country not in (row["country"]["id"],row.get("countryiso3code")):
            raise ValueError("Mismatched or duplicate observation")
        v=row["value"]
        if v is not None:
            if isinstance(v,bool) or not isinstance(v,(int,float,Decimal)) or not math.isfinite(v): raise ValueError("Invalid observation")
            v=str(Decimal(str(v)))
        rows[year]={"year":year,"value":v,"indicator_name":row["indicator"]["value"],"country_name":row["country"]["value"],"unit":row.get("unit") or None}
    result={"provider":"World Bank","dataset":"World Development Indicators","country":country,"indicator":indicator,"source_url":url,"retrieved_at":datetime.now(timezone.utc).isoformat(),"observations":[rows.get(y,{"year":y,"value":None,"unit":None}) for y in range(start,end+1)],"publication_ready":False}
    result["sha256"]=fingerprint(result)
    return result

def fingerprint(data):
    return hashlib.sha256(json.dumps({k:v for k,v in data.items() if k!="sha256"},sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def chart_data(series,unit):
    if fingerprint(series)!=series.get("sha256"): raise ValueError("Series digest mismatch")
    if not isinstance(unit,str) or not unit.strip(): raise ValueError("Explicit unit required")
    rows=series["observations"]
    if not rows or any(r["value"] is None for r in rows): raise ValueError("Missing observations; do not interpolate")
    if any(r.get("unit") and r["unit"]!=unit for r in rows): raise ValueError("Unit mismatch")
    return {"labels":[str(r["year"]) for r in rows],"values":[r["value"] for r in rows],"unit":unit,"unit_verified":False,"source_url":series["source_url"],"series_sha256":series["sha256"],"publication_ready":False}

def compare(series,year,claimed):
    if fingerprint(series)!=series.get("sha256"): raise ValueError("Series digest mismatch")
    row=next((r for r in series["observations"] if r["year"]==year),None)
    if row is None or row["value"] is None: return {"status":"missing"}
    try: value=Decimal(str(claimed))
    except Exception as exc: raise ValueError("Invalid claimed number") from exc
    if not value.is_finite(): raise ValueError("Invalid claimed number")
    return {"status":"exact_match" if value==Decimal(row["value"]) else "mismatch","observed":row["value"],"year":year,"source_url":series["source_url"],"semantic_verified":False}
