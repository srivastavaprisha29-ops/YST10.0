"""Only chart exact audited numbers from the unchanged reviewed draft."""
from decimal import Decimal
from statistics_evidence import fingerprint
from procedural_visual import frame
from PIL import ImageDraw,ImageFont

def select(script,report):
    if not report:return []
    candidate=report.get("correction",{}).get("candidate") or {}
    audit=report.get("audit") if script==report.get("script") else candidate.get("audit") if script==candidate.get("script") else None
    if not audit:return []
    charts=[]
    for claim in audit.get("claims",[]):
        if claim.get("status")!="exact_match":continue
        start,end=claim["start"],claim["end"]
        if script[start:end]!=claim["literal"]:continue
        key=claim.get("series_sha256")
        s=report.get("series",{}).get(key)
        if not s or fingerprint(s)!=key:continue
        row=next((r for r in s["observations"] if r["year"]==claim.get("year")),None)
        if not row or not row.get("unit") or row["value"] is None:continue
        v=Decimal(row["value"])
        if not v.is_finite() or not 0<v<=10**12 or v!=Decimal(claim["literal"].replace(",","").replace("%","").strip()):continue
        charts.append({"start":start,"end":end,"kind":"bar","title":(s["country"]+" | "+s["indicator"])[:100],"labels":[str(row["year"])],"values":[float(v)],"exact_value":str(v),"unit":row["unit"],"source":s["provider"],"source_url":s["source_url"],"series_sha256":key})
    return charts

def artwork(chart):
    im=frame(chart,1280,720,1)
    d=ImageDraw.Draw(im);font=ImageFont.load_default(size=22)
    d.text((80,620),f'{chart["exact_value"]} {chart["unit"][:60]} | {chart["source"][:40]}',font=font,fill="white")
    d.text((80,655),"Numerical match; context requires review",font=font,fill="white")
    return im
