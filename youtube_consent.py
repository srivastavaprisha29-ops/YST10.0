import secrets
import hashlib
import base64
import time
import urllib.parse
import urllib.request
import threading
from youtube_auth import TokenProvider

SCOPE="https://www.googleapis.com/auth/yt-analytics.readonly"
REDIRECT="http://127.0.0.1:8000/channel-auth/callback"

class Consent:
    def __init__(self,env,fetch=None,clock=time.monotonic):
        self.env=env
        self.fetch=fetch or TokenProvider._fetch
        self.clock=clock
        self.lock=threading.Lock()
        self.pending=None
        self.provider=None

    def start(self):
        if not self.env.get("YST_YOUTUBE_CLIENT_ID") or not self.env.get("YST_YOUTUBE_CLIENT_SECRET"):raise ValueError("Configure OAuth client")
        with self.lock:
            state=secrets.token_urlsafe(32)
            verifier=secrets.token_urlsafe(64)
            self.pending=(state,verifier,self.clock()+600)
        challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
        return "https://accounts.google.com/o/oauth2/v2/auth?"+urllib.parse.urlencode({"client_id":self.env["YST_YOUTUBE_CLIENT_ID"],"redirect_uri":REDIRECT,"response_type":"code","scope":SCOPE,"access_type":"offline","prompt":"consent","state":state,"code_challenge":challenge,"code_challenge_method":"S256"})

    def finish(self,state,code):
        with self.lock:
            pending=self.pending
            if not pending or not secrets.compare_digest(pending[0],state) or self.clock()>pending[2]:raise ValueError("Invalid or expired authorization state")
            self.pending=None
            if not code:raise ValueError("Authorization denied")
            fields={"client_id":self.env["YST_YOUTUBE_CLIENT_ID"],"client_secret":self.env["YST_YOUTUBE_CLIENT_SECRET"],"redirect_uri":REDIRECT,"code":code,"code_verifier":pending[1],"grant_type":"authorization_code"}
            result=self.fetch(urllib.request.Request("https://oauth2.googleapis.com/token",data=urllib.parse.urlencode(fields).encode(),headers={"Content-Type":"application/x-www-form-urlencoded"}))
            refresh=result.get("refresh_token")
            if not isinstance(refresh,str) or not refresh or any(c.isspace() for c in refresh):raise ValueError("Refresh authorization missing")
            self.provider=TokenProvider({"YST_YOUTUBE_CLIENT_ID":fields["client_id"],"YST_YOUTUBE_CLIENT_SECRET":fields["client_secret"],"YST_YOUTUBE_REFRESH_TOKEN":refresh},self.fetch,self.clock)

    def access(self):
        with self.lock:provider=self.provider
        return provider.access() if provider else ""

    def disconnect(self):
        with self.lock:
            self.pending=None
            self.provider=None
