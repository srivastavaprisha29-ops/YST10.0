"""Read-only channel analytics; never substitute editorial estimates."""
import json
import urllib.request
import urllib.parse
from datetime import date

def report(token,start,end,fetch=None):
    if not token or any(c.isspace() for c in token):raise ValueError("Authorized access token required")
    a,b=date.fromisoformat(start),date.fromisoformat(end)
    if a>b or b>date.today():raise ValueError("Invalid date range")
    metrics="views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost"
    url="https://youtubeanalytics.googleapis.com/v2/reports?"+urllib.parse.urlencode({"ids":"channel==MINE","startDate":start,"endDate":end,"metrics":metrics,"dimensions":"day","sort":"day"})
    request=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/json"})
    if fetch is None:
        def fetch(req):
            with urllib.request.urlopen(req,timeout=30) as response:
                raw=response.read(2000001)
            if len(raw)>2000000:raise ValueError("Analytics response too large")
            return json.loads(raw)
    data=fetch(request)
    headers=[h["name"] for h in data["columnHeaders"]]
    if headers!=["day"]+metrics.split(","):raise ValueError("Unexpected analytics schema")
    rows=data.get("rows",[])
    if any(len(row)!=len(headers) for row in rows):raise ValueError("Invalid analytics row")
    return {"source":"YouTube Analytics API","measured_analytics":True,"start":start,"end":end,"rows":[dict(zip(headers,row)) for row in rows],"publication_ready":False}
