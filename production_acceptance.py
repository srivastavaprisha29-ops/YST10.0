"""Read-only local production evidence summary. No inference or publication."""
import argparse
import json
import math
import sqlite3
from pathlib import Path

def summarize(jobs):
    rows=[]
    for job in jobs:
        if job.get("kind")!="video" or job.get("status")!="completed":continue
        r=job.get("result") or {}
        duration=r.get("duration_seconds")
        wall=r.get("production_wall_seconds")
        if any(type(v) not in (int,float) or not math.isfinite(v) or v<=0 for v in (duration,wall)):continue
        rows.append({"job_id":job["id"],"duration_seconds":duration,"wall_seconds":wall,"neural":r.get("voice_mode")=="neural","generated_visuals":bool(r.get("generated_count",0)),"reused":bool(r.get("reused_audio_count",0) or r.get("reused_visual_count",0))})
    groups={}
    for label,subset in (("all",rows),("fresh_ai_media",[r for r in rows if r["neural"] and r["generated_visuals"] and not r["reused"]])):
        duration=sum(r["duration_seconds"] for r in subset)
        wall=sum(r["wall_seconds"] for r in subset)
        groups[label]={"jobs":len(subset),"finished_seconds":duration,"render_wall_seconds":wall,"finished_minutes_per_render_hour":60*duration/wall if wall else None}
    return {"groups":groups,"jobs":rows,"target_minutes_per_hour":15,"sustained_daily_capacity_verified":False,"publication_ready":False,"limitations":["Render time excludes research, script generation, idle time and human review.","Generated visual count does not establish visual quality or full AI coverage.","No sustained thermal or reliability test is implied."]}

def read(db):
    uri=Path(db).resolve().as_uri()+"?mode=ro"
    with sqlite3.connect(uri,uri=True) as conn:
        conn.row_factory=sqlite3.Row
        jobs=[]
        for row in conn.execute("SELECT id,kind,status,result FROM jobs WHERE kind='video' AND status='completed'"):
            item=dict(row)
            item["result"]=json.loads(item["result"] or "{}")
            jobs.append(item)
    return summarize(jobs)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--db",default="output/projects.sqlite3")
    args=p.parse_args()
    print(json.dumps(read(args.db),indent=2))
