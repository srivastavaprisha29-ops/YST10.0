"""Real Chromium workflow with real media tools and deterministic research fixture."""
import os
import sys
import tempfile
import threading
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import uvicorn
from playwright.sync_api import sync_playwright,expect
import app_backend
from statistics_evidence import fingerprint

def fixture(*args,**kwargs):
    script="There are 42 people in this test."
    s={"country":"IND","indicator":"TEST","provider":"Fixture","source_url":"https://example.org","observations":[{"year":2020,"value":"42","unit":"people"}]}
    key=fingerprint(s);s["sha256"]=key
    return {"status":"review_required","script":script,"sources":[],"series":{key:s},"audit":{"claims":[{"status":"exact_match","start":10,"end":12,"literal":"42","year":2020,"series_sha256":key}]},"publication_ready":False}

if __name__=="__main__":
    os.environ["YST_USER_AGENT"]="YST CI fixture"
    app_backend.execute=fixture
    app_backend.draft_fiction=lambda *a,**k:{'status':'fiction_review_required','fictional':True,'script':'A fictional city dreamed beneath the moon.','sources':[],'series':{},'publication_ready':False}
    with tempfile.TemporaryDirectory() as tmp:
        app=app_backend.create_app(Path(tmp)/"db.sqlite")
        server=uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=18765,log_level="warning"))
        thread=threading.Thread(target=server.run,daemon=True);thread.start()
        try:
            for _ in range(100):
                if server.started:break
                time.sleep(.1)
            assert server.started
            with sync_playwright() as p:
                browser=p.chromium.launch()
                page=browser.new_page(accept_downloads=True)
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                page.on("dialog",lambda d:d.accept())
                page.goto("http://127.0.0.1:18765/")
                page.locator("#checkRuntime").click()
                expect(page.locator("#runtimeState")).to_contain_text("ffmpeg: available")
                page.locator("#topic").fill("Fixture population")
                page.locator("#duration").fill("15")
                page.locator("#save").click()
                expect(page.locator("#status")).to_have_text("Completed")
                page.locator("#pipeline").click()
                expect(page.locator("#jobState")).to_contain_text("review_required",timeout=30000)
                page.locator("#useOriginal").click()
                expect(page.locator("#script")).to_have_value(fixture()["script"])
                page.locator("#save").click()
                expect(page.locator("#status")).to_have_text("Completed")
                page.locator("#produceVideo").click()
                expect(page.locator("#videoState")).to_contain_text("completed",timeout=180000)
                expect(page.locator("#downloadVideo")).to_be_visible()
                expect(page.locator("#measuredTimeline button").first).to_be_visible()
                with page.expect_download() as download:
                    page.locator("#downloadVideo").click()
                assert b"ftyp" in Path(download.value.path()).read_bytes()[:32]
                url=page.locator("#downloadEvidence").get_attribute("href")
                evidence=page.request.get("http://127.0.0.1:18765"+url).json()
                assert evidence[0]["chart"]["exact_value"]=="42",evidence
                page.reload()
                page.locator("#projects").select_option(label="Fixture population")
                page.locator("#open").click()
                expect(page.locator("#status")).to_have_text("Completed")
                page.locator("#resumeVideo").click()
                expect(page.locator("#downloadVideo")).to_be_visible(timeout=30000)
                page.locator("#regenerateScene").fill("0")
                page.locator("#regenerateVideo").click()
                expect(page.locator("#videoState")).to_contain_text("reused 1 / 1 visuals; reused 1 narration clips",timeout=180000)
                page.locator("#regenerateScene").fill("1")
                page.locator("#regenerateVideo").click()
                expect(page.locator("#videoState")).to_contain_text("reused 0 / 1 visuals",timeout=180000)
                page.locator("#shortEnd").fill("1.5")
                page.locator("#makeShort").click()
                expect(page.locator("#shortState")).to_contain_text("completed",timeout=180000)
                with page.expect_download() as short_download:
                    page.locator("#shortDownload").click()
                import subprocess,json
                probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",short_download.value.path()]))
                stream=next(s for s in probe["streams"] if s["codec_type"]=="video")
                assert (stream["width"],stream["height"])==(720,1280)
                page.locator("#thumbText").fill("Fixture thumbnail")
                page.locator("#makeThumbnail").click()
                expect(page.locator("#thumbState")).to_contain_text("completed",timeout=30000)
                with page.expect_download() as thumb:
                    page.locator("#thumbDownload").click()
                from PIL import Image
                with Image.open(thumb.value.path()) as im:
                    assert im.size==(1280,720) and im.format=="JPEG"
                page.locator("#new").click()
                page.locator("#topic").fill("Fiction fixture")
                page.locator("#duration").fill("15")
                page.locator("#contentMode").select_option("fiction")
                page.locator("#pipeline").click()
                expect(page.locator("#jobState")).to_contain_text("fiction_review_required",timeout=30000)
                page.locator("#useOriginal").click()
                expect(page.locator("#script")).to_have_value("A fictional city dreamed beneath the moon.")
                assert not errors,errors
                browser.close()
        finally:
            server.should_exit=True;thread.join(timeout=20)
