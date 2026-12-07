"""Local durable queue; one worker process, explicit recovery of interrupted jobs."""
import sqlite3
import json
import uuid
from contextlib import closing

class Queue:
    def __init__(self,path):
        self.path=path
        with closing(self.connect()) as db,db:
            db.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, project_id TEXT NOT NULL, revision INTEGER NOT NULL, kind TEXT NOT NULL, payload TEXT NOT NULL, status TEXT NOT NULL, result TEXT, error TEXT)")
    def connect(self):
        return sqlite3.connect(self.path,timeout=10)
    def submit(self,project,kind,payload):
        if kind not in ("research","draft","pipeline","video","creative","short","highlights","intelligence","thumbnail"): raise ValueError("Unsupported job")
        jid=uuid.uuid4().hex
        with closing(self.connect()) as db,db:
            db.execute("INSERT INTO jobs VALUES (?,?,?,?,?,'queued',NULL,NULL)",(jid,project["id"],project["revision"],kind,json.dumps(payload,allow_nan=False)))
        return self.get(jid)
    def get(self,jid):
        with closing(self.connect()) as db:
            db.row_factory=sqlite3.Row
            row=db.execute("SELECT * FROM jobs WHERE id=?",(jid,)).fetchone()
        if row is None: return None
        result=dict(row)
        for key in ("payload","result"):
            if result[key] is not None: result[key]=json.loads(result[key])
        return result
    def list_project(self,pid):
        with closing(self.connect()) as db:
            db.row_factory=sqlite3.Row
            return [dict(r) for r in db.execute("SELECT id,project_id,revision,kind,status,error FROM jobs WHERE project_id=? ORDER BY rowid DESC LIMIT 100",(pid,))]
    def claim(self):
        with closing(self.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            row=db.execute("SELECT id FROM jobs WHERE status='queued' ORDER BY rowid LIMIT 1").fetchone()
            if row is None: return None
            db.execute("UPDATE jobs SET status='running' WHERE id=?",(row[0],))
        return self.get(row[0])
    def stage(self,jid,stage):
        with closing(self.connect()) as db,db:
            db.execute("UPDATE jobs SET result=? WHERE id=? AND status='running'",(json.dumps({"stage":stage}),jid))
    def finish(self,jid,result=None,error=None):
        with closing(self.connect()) as db,db:
            db.execute("UPDATE jobs SET status=?,result=?,error=? WHERE id=? AND status='running'",("failed" if error else "completed",None if error else json.dumps(result,allow_nan=False),error,jid))
    def recover(self):
        # Call only when the previous worker is confirmed stopped.
        with closing(self.connect()) as db,db:
            return db.execute("UPDATE jobs SET status='failed',error='Interrupted worker' WHERE status='running'").rowcount
    def retry(self,jid):
        with closing(self.connect()) as db,db:
            return bool(db.execute("UPDATE jobs SET status='queued',error=NULL,result=NULL WHERE id=? AND status='failed'",(jid,)).rowcount)
    def work_once(self,handlers):
        job=self.claim()
        if job is None: return False
        try:
            result=handlers[job["kind"]](job)
            self.finish(job["id"],result=result)
        except Exception as exc:
            stage=(self.get(job["id"]).get("result") or {}).get("stage","starting")
            # Do not expose arbitrary exception strings, paths or credentials.
            hints={"research":"Check local Ollama and internet access.","writing":"Check model response and evidence; retry or provide reviewed narration.","narration":"Check voice configuration and speech executable.","visuals":"Check local visual workflow and model availability.","soundtrack mixing":"Check approved soundtrack configuration and FFmpeg.","assembly":"Check FFmpeg and available disk space.","editorial analysis":"Check local Ollama and retry."}
            self.finish(job["id"],error=f"{stage}: {type(exc).__name__}. {hints.get(stage,'Inspect local service logs and retry.')}")
        return True
