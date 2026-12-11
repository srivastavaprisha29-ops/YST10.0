import os
import json
import time
import threading
import urllib.request
import urllib.parse

class TokenProvider:
    def __init__(self,env=None,fetch=None,clock=time.monotonic):
        self.env=os.environ if env is None else env
        self.fetch=fetch or self._fetch
        self.clock=clock
        self.lock=threading.Lock()
        self.token=""
        self.expires=0

    @staticmethod
    def _fetch(request):
        with urllib.request.urlopen(request,timeout=20) as response:
            raw=response.read(65537)
        if len(raw)>65536:raise ValueError("OAuth response too large")
        return json.loads(raw)

    def access(self):
        with self.lock:
            fields={k:self.env.get("YST_YOUTUBE_"+k.upper(),"") for k in ("client_id","client_secret","refresh_token")}
            if not all(fields.values()):
                if any(fields.values()):raise ValueError("Incomplete OAuth configuration")
                return self.env.get("YST_YOUTUBE_ACCESS_TOKEN","")
            if self.token and self.clock()<self.expires:return self.token
            request=urllib.request.Request("https://oauth2.googleapis.com/token",data=urllib.parse.urlencode({**fields,"grant_type":"refresh_token"}).encode(),headers={"Content-Type":"application/x-www-form-urlencoded"})
            result=self.fetch(request)
            token=result.get("access_token")
            expiry=result.get("expires_in")
            if not isinstance(token,str) or not token or any(c.isspace() for c in token) or type(expiry) is not int or not 1<=expiry<=86400:raise ValueError("Invalid OAuth response")
            if str(result.get("token_type","")).lower()!="bearer":raise ValueError("Invalid token type")
            self.token=token
            self.expires=self.clock()+max(0,expiry-60)
            return token
