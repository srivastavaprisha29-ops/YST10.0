import sys
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from app_backend import create_app
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        with TestClient(create_app(Path(tmp)/"db.sqlite")) as c:
            p=c.post("/projects",json={"topic":"Test topic","duration_seconds":15,"script":"This is a complete local video test.\n\nThis is the second scene."}).json()
            url="/projects/"+p["id"]+"/jobs/video"
            assert c.post(url+"?revision=0").status_code==409
            j=c.post(url+"?revision=1").json()
            status=c.get("/jobs/"+j["id"]).json()
            assert status["status"]=="completed",status
            base="/jobs/"+j["id"]+"/media/"
            assert c.get(base+"video.mp4").status_code==200
            assert b"ftyp" in c.get(base+"video.mp4").content[:32]
            assert b"-->" in c.get(base+"captions.srt").content
            assert c.get(base+"unknown").status_code==404
            assert c.get("/projects/"+p["id"]+"/jobs").json()[0]["id"]==j["id"]
