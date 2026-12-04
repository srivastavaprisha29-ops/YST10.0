"""Local-first project API. Not intended for public multi-user deployment."""
import json
import sqlite3
import uuid
from pathlib import Path
from contextlib import closing
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from statistics_evidence import world_bank
from statistical_series import imf
from script_audit import audit

class ProjectInput(BaseModel):
    topic: str=Field(min_length=1,max_length=1000)
    duration_seconds: int=Field(ge=15,le=3600)
    script: str=Field(default="",max_length=100000)

class StatsInput(BaseModel):
    provider: str
    country: str
    indicator: str
    start: int
    end: int

class AuditInput(BaseModel):
    bindings: list[dict]=Field(max_length=10000)
    series: dict

def create_app(db_path="output/projects.sqlite3",providers=None):
    path=Path(db_path)
    path.parent.mkdir(parents=True,exist_ok=True)
    providers={"world_bank":world_bank,"imf":imf} if providers is None else providers
    def connect():
        return sqlite3.connect(path,timeout=10)
    with closing(connect()) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, revision INTEGER NOT NULL, body TEXT NOT NULL)")
    app=FastAPI(title="YST Studio local API",version="0.1.0")
    def read(pid):
        with closing(connect()) as db:
            row=db.execute("SELECT revision,body FROM projects WHERE id=?",(pid,)).fetchone()
        if row is None: raise HTTPException(404,"Project not found")
        return {"id":pid,"revision":row[0],**json.loads(row[1])}
    @app.get("/health")
    def health():
        return {"status":"ok","scope":"local"}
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
    return app
