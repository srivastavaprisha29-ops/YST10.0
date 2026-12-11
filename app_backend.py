"""Local-first project API. Not intended for public multi-user deployment."""
import json
import logging
import threading
from studio_production import produce as produce_video
import os
from production_jobs import Queue
from research_pipeline import execute
from fiction_script import draft as draft_fiction
from creative_director import direct
from youtube_intelligence import analyze
from thumbnail import render as render_thumbnail
from channel_analytics import report as channel_report
from youtube_auth import TokenProvider
from youtube_consent import Consent
from fastapi import Request
from fastapi.responses import RedirectResponse
from shorts_render import render as render_short
from shorts_intelligence import suggest,captions
import tempfile
from fastapi import BackgroundTasks
from ai_tools import run
from narrative import brief, produce
import sqlite3
import uuid
from pathlib import Path
from contextlib import closing, asynccontextmanager
from local_worker import ownership
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Literal
from statistics_evidence import world_bank
from statistical_series import imf
from script_audit import audit

class SceneDirection(BaseModel):
    purpose: str=Field(min_length=1,max_length=300)
    visual_prompt: str=Field(min_length=1,max_length=1500)
    camera: str=Field(min_length=1,max_length=200)
    narration: str=Field(default="",max_length=3000)

class ProjectInput(BaseModel):
    topic: str=Field(min_length=1,max_length=1000)
    duration_seconds: int=Field(ge=15,le=3600)
    script: str=Field(default="",max_length=100000)
    aesthetic: str=Field(default="documentary",min_length=1,max_length=200)
    creative_brief: str=Field(default="",max_length=2000)
    transition: Literal["cut","fade"]="cut"
    music: bool=False
    music_level: float=Field(default=0.15,ge=0.01,le=0.35)
    voice_mode: Literal["standard","neural"]="standard"
    narration_speed: int=Field(default=150,ge=90,le=220)
    format: Literal["landscape","vertical"]="landscape"
    storyboard: list[SceneDirection]=Field(default_factory=list,max_length=100)

class ThumbnailInput(BaseModel):
    text: str=Field(min_length=1,max_length=100)
    prompt: str=Field(default='',max_length=1800)
    layout: Literal['left','center']='left'
    ai: bool=False

class ShortInput(BaseModel):
    source_job: str
    start: float=Field(ge=0)
    end: float=Field(gt=0)
    framing: Literal["fit","crop"]="fit"

class StatsInput(BaseModel):
    provider: str
    country: str
    indicator: str
    start: int
    end: int

class AuditInput(BaseModel):
    bindings: list[dict]=Field(max_length=10000)
    series: dict

class ResearchInput(BaseModel):
    content_mode: Literal["factual","fiction"]="factual"
    model: str=Field(default="qwen2.5:7b",max_length=100)
    max_calls: int=Field(default=6,ge=1,le=12)

class DraftInput(BaseModel):
    sources: list[dict]=Field(max_length=100)
    model: str=Field(default="qwen2.5:7b",max_length=100)

class CallbackLogFilter(logging.Filter):
    def filter(self,record):
        if "/channel-auth/callback" in record.getMessage():
            record.msg="OAuth callback request (redacted)"
            record.args=()
        return True

def create_app(db_path="output/projects.sqlite3",providers=None,investigator=run,drafter=produce):
    logger=logging.getLogger('uvicorn.access')
    if not any(isinstance(f,CallbackLogFilter) for f in logger.filters):logger.addFilter(CallbackLogFilter())
    path=Path(db_path)
    path.parent.mkdir(parents=True,exist_ok=True)
    providers={"world_bank":world_bank,"imf":imf} if providers is None else providers
    def connect():
        return sqlite3.connect(path,timeout=10)
    with closing(connect()) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, revision INTEGER NOT NULL, body TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, project_id TEXT NOT NULL, revision INTEGER NOT NULL, kind TEXT NOT NULL, body TEXT NOT NULL)")
    queue=Queue(path)
    @asynccontextmanager
    async def lifespan(app):
        with ownership(path):
            queue.recover()
            worker=threading.Thread(target=drain,daemon=True)
            worker.start()
            try:yield
            finally:
                import asyncio
                await asyncio.to_thread(worker.join)
    app=FastAPI(title="YST Studio local API",version="0.1.0",lifespan=lifespan)
    def read(pid):
        with closing(connect()) as db:
            row=db.execute("SELECT revision,body FROM projects WHERE id=?",(pid,)).fetchone()
        if row is None: raise HTTPException(404,"Project not found")
        return {"id":pid,"revision":row[0],"aesthetic":"documentary","creative_brief":"","storyboard":[],"format":"landscape","voice_mode":"standard","narration_speed":150,"transition":"cut","music":False,"music_level":0.15,**json.loads(row[1])}
    @app.get("/media-readiness")
    def media_readiness():
        from media_readiness import report
        return report()
    @app.get("/health")
    def health():
        import shutil
        import urllib.request
        tools={name:bool(shutil.which(name)) for name in ("ffmpeg","ffprobe","espeak-ng")}
        try:
            with urllib.request.urlopen("http://127.0.0.1:11434/api/tags",timeout=2) as response:
                models=[m["name"] for m in json.loads(response.read(1000000)).get("models",[])]
            reachable=True
        except (OSError,ValueError,KeyError,TypeError):models=[];reachable=False
        return {"status":"ok","scope":"local","tools":tools,"ollama_reachable":reachable,"models":models,"research_configured":bool(os.environ.get("YST_USER_AGENT","").strip()),"voice_configured":bool(os.environ.get("YST_VOICE_CONFIG")),"visual_configured":bool(os.environ.get("YST_VISUAL_CONFIG")),"music_configured":bool(os.environ.get("YST_MUSIC_CONFIG"))}
    @app.post("/projects",status_code=201)
    def create(body:ProjectInput):
        pid=uuid.uuid4().hex
        with closing(connect()) as db, db:
            db.execute("INSERT INTO projects VALUES (?,?,?)",(pid,1,body.model_dump_json()))
        return read(pid)
    @app.get("/projects")
    def projects():
        with closing(connect()) as db:
            rows=db.execute("SELECT id,revision,body FROM projects ORDER BY rowid DESC LIMIT 100").fetchall()
        return [{"id":pid,"revision":rev,"topic":json.loads(body)["topic"]} for pid,rev,body in rows]
    @app.get("/projects/{pid}")
    def get(pid:str):
        return read(pid)
    @app.put("/projects/{pid}")
    def update(pid:str,revision:int,body:ProjectInput):
        read(pid)
        with closing(connect()) as db, db:
            changed=db.execute("UPDATE projects SET revision=revision+1,body=? WHERE id=? AND revision=?",(body.model_dump_json(),pid,revision)).rowcount
            if not changed: raise HTTPException(409,"Project revision conflict")
        return read(pid)
    channel_tokens=TokenProvider()
    channel_consent=Consent(os.environ)
    @app.post('/channel-auth/start')
    def channel_start(request:Request):
        if request.headers.get('origin')!='http://127.0.0.1:8000':raise HTTPException(403,'Local origin required')
        try:return {'url':channel_consent.start()}
        except ValueError:raise HTTPException(503,'Configure local OAuth client first')
    @app.get('/channel-auth/callback')
    def channel_callback(state:str='',code:str=''):
        try:channel_consent.finish(state,code)
        except (OSError,ValueError,KeyError,TypeError):raise HTTPException(400,'Channel authorization failed')
        return RedirectResponse('/#channelAnalytics',status_code=303,headers={'Referrer-Policy':'no-referrer','Cache-Control':'no-store'})
    @app.post('/channel-auth/disconnect')
    def channel_disconnect(request:Request):
        if request.headers.get('origin')!='http://127.0.0.1:8000':raise HTTPException(403,'Local origin required')
        channel_consent.disconnect()
        return {'disconnected':True}
    @app.get("/channel-analytics")
    def analytics(start:str,end:str):
        try:token=channel_consent.access() or channel_tokens.access()
        except (OSError,ValueError,KeyError,TypeError):raise HTTPException(503,"Channel authorization unavailable; check local configuration")
        if not token:raise HTTPException(503,"Channel authorization is not configured")
        try:return channel_report(token,start,end)
        except ValueError:raise HTTPException(422,"Invalid date range or analytics response")
        except (OSError,KeyError,TypeError):raise HTTPException(502,"Analytics provider unavailable or authorization expired")

    @app.post("/statistics")
    def stats(body:StatsInput):
        if body.provider not in providers: raise HTTPException(422,"Unsupported provider")
        try: return providers[body.provider](body.country,body.indicator,body.start,body.end)
        except ValueError: raise HTTPException(422,"Invalid statistical request or response")
        except (OSError,KeyError,TypeError,RuntimeError): raise HTTPException(502,"Statistical provider unavailable")
    @app.post("/projects/{pid}/audit")
    def audit_project(pid:str,body:AuditInput):
        project=read(pid)
        try: report=audit(project["script"],body.bindings,body.series)
        except (ValueError,KeyError,TypeError,ArithmeticError): raise HTTPException(422,"Invalid audit input")
        return {"project_id":pid,"revision":project["revision"],"audit":report}
    def store_report(project,kind,report):
        rid=uuid.uuid4().hex
        with closing(connect()) as db, db:
            db.execute("INSERT INTO reports VALUES (?,?,?,?,?)",(rid,project["id"],project["revision"],kind,json.dumps(report,allow_nan=False)))
        return {"id":rid,"project_id":project["id"],"revision":project["revision"],"kind":kind,"report":report}
    @app.post("/projects/{pid}/research")
    def research_project(pid:str,body:ResearchInput):
        project=read(pid)
        agent=os.environ.get("YST_USER_AGENT","")
        if not agent.strip(): raise HTTPException(503,"Research user agent not configured")
        try: report=investigator(project["topic"],agent,model=body.model,max_calls=body.max_calls)
        except (ValueError,KeyError,TypeError,OSError,RuntimeError,ArithmeticError): raise HTTPException(502,"Research failed")
        return store_report(project,"research",report)
    @app.post("/projects/{pid}/draft")
    def draft_project(pid:str,body:DraftInput):
        project=read(pid)
        seconds=project["duration_seconds"]
        try:
            spec=brief(project["topic"],mode="short" if seconds<=180 else "long",seconds=seconds)
            report=drafter(spec,body.sources,model=body.model,max_rounds=0)
        except (ValueError,KeyError,TypeError,OSError,RuntimeError,ArithmeticError): raise HTTPException(502,"Draft generation failed")
        return store_report(project,"draft",report)
    @app.get("/projects/{pid}/reports")
    def reports(pid:str):
        project=read(pid)
        with closing(connect()) as db:
            rows=db.execute("SELECT id,revision,kind,body FROM reports WHERE project_id=? ORDER BY rowid DESC LIMIT 50",(pid,)).fetchall()
        return [{"id":rid,"revision":rev,"kind":kind,"stale":rev!=project["revision"],"report":json.loads(body)} for rid,rev,kind,body in rows]
    artifacts=path.parent/"video-jobs"
    def execute_job(job):
        p=job["payload"]
        if job["kind"]=="thumbnail":
            queue.stage(job["id"],"thumbnail rendering")
            artifacts.mkdir(parents=True,exist_ok=True)
            target=artifacts/(job["id"]+"-"+uuid.uuid4().hex)
            with tempfile.TemporaryDirectory(dir=artifacts) as tmp:
                work=Path(tmp)/"thumbnail";work.mkdir()
                result=render_thumbnail(p["text"],p["prompt"],work/"thumbnail.jpg",p["layout"],p["ai"])
                work.rename(target)
            return {**result,"artifact_id":target.name}
        if job["kind"]=="intelligence":
            queue.stage(job["id"],"editorial analysis")
            return analyze(p["topic"],p["script"],p["aesthetic"],model=p["model"])
        if job["kind"]=="highlights":
            queue.stage(job["id"],"AI highlight selection")
            source=(artifacts/p["source_artifact"]/"audio/audio.json").resolve()
            if not source.is_relative_to(artifacts.resolve()):raise ValueError("Invalid source")
            return {"clips":suggest(json.loads(source.read_text()),p["model"]),"source_job":p["source_job"],"publication_ready":False}
        if job["kind"]=="short":
            queue.stage(job["id"],"vertical rendering")
            artifacts.mkdir(parents=True,exist_ok=True)
            target=artifacts/(job["id"]+"-"+uuid.uuid4().hex)
            source=(artifacts/p["source_artifact"]/"video.mp4").resolve()
            if not source.is_relative_to(artifacts.resolve()):raise ValueError("Invalid source")
            with tempfile.TemporaryDirectory(dir=artifacts) as tmp:
                work=Path(tmp)/"clip";work.mkdir()
                result=render_short(source,work/"video.mp4",p["start"],p["end"],framing=p.get("framing","fit"))
                report=json.loads((source.parent/"audio/audio.json").read_text())
                (work/"audio").mkdir()
                (work/"audio/captions.srt").write_text(captions(report,p["start"],p["end"]),encoding="utf-8")
                result["caption_review_required"]=True
                work.rename(target)
            return {**result,"artifact_id":target.name}
        if job["kind"]=="creative":
            queue.stage(job["id"],"creative planning")
            return direct(p["topic"],p["duration_seconds"],p["aesthetic"],p["creative_brief"],p["script"],model=p["model"])
        if job["kind"]=="video":
            target=artifacts/job["id"]
            if target.exists():
                # A previous attempt may have published before the job record was committed.
                target=artifacts/(job["id"]+"-"+uuid.uuid4().hex)
            result=produce_video(p["script"],p["topic"],target,lambda stage:queue.stage(job["id"],stage),evidence=p.get("evidence"),aesthetic=p.get("aesthetic","documentary"),storyboard=p.get("storyboard",[]),voice_mode=p.get("voice_mode","standard"),speed=p.get("narration_speed",150),music=p.get("music",False),music_level=p.get("music_level",0.15),transition=p.get("transition","cut"),reuse_root=(artifacts/p["reuse_artifact"]) if p.get("reuse_artifact") else None,regenerate_scene=p.get("regenerate_scene",0))
            if p.get("format")=="vertical":
                queue.stage(job["id"],"vertical export")
                if not 1<=result["duration_seconds"]<=180:raise ValueError("Rendered narration must fit the 180-second vertical limit; shorten the script")
                render_short(target/"video.mp4",target/"vertical.mp4",0,result["duration_seconds"])
                (target/"vertical.mp4").replace(target/"video.mp4")
                result["format"]="vertical"
            return {**result,"artifact_id":target.name}
        if job["kind"]=="pipeline" and p.get("content_mode")=="fiction":
            queue.stage(job["id"],"fictional writing")
            return draft_fiction(p["topic"],p["duration_seconds"],p["aesthetic"],p["creative_brief"],model=p["model"])
        if job["kind"]=="pipeline":
            agent=os.environ.get("YST_USER_AGENT","")
            if not agent.strip(): raise ValueError("Research user agent missing")
            return execute(p["topic"],p["duration_seconds"],agent,model=p["model"],max_calls=p["max_calls"],investigator=investigator,drafter=drafter,aesthetic=p.get("aesthetic","documentary"),creative_brief=p.get("creative_brief",""),stage=lambda s:queue.stage(job["id"],s))
        if job["kind"]=="research":
            agent=os.environ.get("YST_USER_AGENT","")
            if not agent.strip(): raise ValueError("Research user agent missing")
            return investigator(p["topic"],agent,model=p["model"],max_calls=p["max_calls"])
        seconds=p["duration_seconds"]
        spec=brief(p["topic"],mode="short" if seconds<=180 else "long",seconds=seconds)
        return drafter(spec,p["sources"],model=p["model"],max_rounds=0)
    worker_lock=threading.Lock()
    def drain():
        with worker_lock:
            while queue.work_once({"research":execute_job,"draft":execute_job,"pipeline":execute_job,"video":execute_job,"creative":execute_job,"short":execute_job,"highlights":execute_job,"intelligence":execute_job,"thumbnail":execute_job}): pass
    @app.post("/projects/{pid}/jobs/research",status_code=202)
    def queue_research(pid:str,body:ResearchInput,background:BackgroundTasks):
        p=read(pid)
        job=queue.submit(p,"research",{"topic":p["topic"],**body.model_dump()})
        background.add_task(drain)
        return job
    @app.post("/projects/{pid}/jobs/draft",status_code=202)
    def queue_draft(pid:str,body:DraftInput,background:BackgroundTasks):
        p=read(pid)
        job=queue.submit(p,"draft",{"topic":p["topic"],"duration_seconds":p["duration_seconds"],**body.model_dump()})
        background.add_task(drain)
        return job
    @app.post("/projects/{pid}/jobs/thumbnail",status_code=202)
    def queue_thumbnail(pid:str,body:ThumbnailInput,background:BackgroundTasks):
        p=read(pid)
        job=queue.submit(p,"thumbnail",body.model_dump())
        background.add_task(drain)
        return job
    @app.post("/projects/{pid}/jobs/intelligence",status_code=202)
    def queue_intelligence(pid:str,body:ResearchInput,background:BackgroundTasks):
        p=read(pid)
        job=queue.submit(p,"intelligence",{"topic":p["topic"],"script":p["script"],"aesthetic":p["aesthetic"],"model":body.model})
        background.add_task(drain)
        return job
    @app.post("/projects/{pid}/jobs/creative",status_code=202)
    def queue_creative(pid:str,body:ResearchInput,background:BackgroundTasks):
        p=read(pid)
        job=queue.submit(p,"creative",{**p,"model":body.model})
        background.add_task(drain)
        return job
    @app.post("/projects/{pid}/jobs/pipeline",status_code=202)
    def queue_pipeline(pid:str,body:ResearchInput,background:BackgroundTasks):
        p=read(pid)
        job=queue.submit(p,"pipeline",{"topic":p["topic"],"duration_seconds":p["duration_seconds"],"aesthetic":p["aesthetic"],"creative_brief":p["creative_brief"],**body.model_dump()})
        background.add_task(drain)
        return job
    @app.post("/projects/{pid}/jobs/video",status_code=202)
    def queue_video(pid:str,revision:int,background:BackgroundTasks,source_job:str="",regenerate_scene:int=0):
        p=read(pid)
        if p["revision"]!=revision: raise HTTPException(409,"Project revision conflict")
        if not p["script"].strip(): raise HTTPException(422,"Reviewed script required")
        if p["format"]=="vertical" and p["duration_seconds"]>180:raise HTTPException(422,"Vertical projects require a duration of at most 180 seconds")
        reuse_artifact=None
        if source_job:
            source=queue.get(source_job)
            if not source or source["project_id"]!=pid or source["kind"]!="video" or source["status"]!="completed":raise HTTPException(422,"Choose a completed video from this project")
            reuse_artifact=source["result"]["artifact_id"]
            if not (artifacts/reuse_artifact).resolve().is_relative_to(artifacts.resolve()):raise HTTPException(422,"Invalid artifact")
        if not 0<=regenerate_scene<=100:raise HTTPException(422,"Invalid scene number")
        evidence=None
        for item in queue.list_project(pid):
            if item["kind"]!="pipeline" or item["status"]!="completed":continue
            prior=queue.get(item["id"])
            result=prior["result"] or {}
            candidate=(result.get("correction") or {}).get("candidate") or {}
            if prior["payload"]["topic"]==p["topic"] and p["script"] in (result.get("script"),candidate.get("script")):
                evidence=result;break
        job=queue.submit(p,"video",{"topic":p["topic"],"script":p["script"],"aesthetic":p["aesthetic"],"storyboard":p["storyboard"],"format":p["format"],"reuse_artifact":reuse_artifact,"regenerate_scene":regenerate_scene,"transition":p["transition"],"music":p["music"],"music_level":p["music_level"],"voice_mode":p["voice_mode"],"narration_speed":p["narration_speed"],"evidence":evidence})
        background.add_task(drain)
        return job
    @app.post("/projects/{pid}/jobs/highlights",status_code=202)
    def queue_highlights(pid:str,source_job:str,body:ResearchInput,background:BackgroundTasks):
        p=read(pid)
        source=queue.get(source_job)
        if not source or source["project_id"]!=pid or source["kind"]!="video" or source["status"]!="completed":
            raise HTTPException(422,"Choose a completed video from this project")
        job=queue.submit(p,"highlights",{"source_job":source_job,"source_artifact":source["result"]["artifact_id"],"model":body.model})
        background.add_task(drain)
        return job
    @app.post("/projects/{pid}/jobs/short",status_code=202)
    def queue_short(pid:str,body:ShortInput,background:BackgroundTasks):
        p=read(pid)
        source=queue.get(body.source_job)
        if not source or source["project_id"]!=pid or source["kind"]!="video" or source["status"]!="completed":
            raise HTTPException(422,"Choose a completed video from this project")
        if not 1<=body.end-body.start<=180 or body.end>source["result"]["duration_seconds"]:
            raise HTTPException(422,"Invalid clip range")
        job=queue.submit(p,"short",{"source_artifact":source["result"]["artifact_id"],"start":body.start,"end":body.end,"framing":body.framing})
        background.add_task(drain)
        return job
    @app.get("/jobs/{jid}/media/{name}")
    def media(jid:str,name:str):
        job=queue.get(jid)
        if not job or job["kind"] not in ("video","short","thumbnail") or job["status"]!="completed": raise HTTPException(404,"Video unavailable")
        allowed={"thumbnail.jpg":"thumbnail.jpg","video.mp4":"video.mp4","captions.srt":"audio/captions.srt","audio.json":"audio/audio.json","visual-evidence.json":"visual-evidence.json"}
        if name not in allowed: raise HTTPException(404,"Unknown artifact")
        root=artifacts.resolve()
        file=(root/job["result"]["artifact_id"]/allowed[name]).resolve()
        if not file.is_relative_to(root) or not file.is_file(): raise HTTPException(404,"Artifact unavailable")
        return FileResponse(file)
    @app.get("/projects/{pid}/jobs")
    def project_jobs(pid:str):
        p=read(pid)
        return [{**j,"stale":j["revision"]!=p["revision"]} for j in queue.list_project(pid)]
    @app.get("/jobs/{jid}")
    def job_status(jid:str):
        job=queue.get(jid)
        if job is None: raise HTTPException(404,"Job not found")
        return {**job,"stale":read(job["project_id"])["revision"]!=job["revision"]}
    @app.post("/jobs/{jid}/retry",status_code=202)
    def retry_job(jid:str,background:BackgroundTasks):
        if not queue.retry(jid): raise HTTPException(409,"Job not failed or missing")
        background.add_task(drain)
        return queue.get(jid)
    web=Path(__file__).resolve().parent/"web"
    app.mount("/workspace",StaticFiles(directory=web),name="workspace")
    @app.get("/",include_in_schema=False)
    def workspace():
        return FileResponse(web/"index.html")
    return app
