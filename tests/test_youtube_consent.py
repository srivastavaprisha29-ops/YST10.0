import unittest
from urllib.parse import urlparse,parse_qs
from youtube_consent import Consent,SCOPE
class ConsentTests(unittest.TestCase):
    def test_flow(self):
        calls=[]
        def fetch(req):
            calls.append(parse_qs(req.data.decode()))
            return {"refresh_token":"fixture"}
        c=Consent({"YST_YOUTUBE_CLIENT_ID":"id","YST_YOUTUBE_CLIENT_SECRET":"secret"},fetch)
        q=parse_qs(urlparse(c.start()).query)
        self.assertEqual(q["scope"],[SCOPE])
        self.assertEqual(q["code_challenge_method"],["S256"])
        with self.assertRaises(ValueError):c.finish("wrong","code")
        c.finish(q["state"][0],"code")
        self.assertIn("code_verifier",calls[0])
        with self.assertRaises(ValueError):c.finish(q["state"][0],"code")
        c.disconnect()
        self.assertEqual(c.access(),"")
    def test_expiry(self):
        now=[0]
        c=Consent({"YST_YOUTUBE_CLIENT_ID":"id","YST_YOUTUBE_CLIENT_SECRET":"secret"},clock=lambda:now[0])
        q=parse_qs(urlparse(c.start()).query)
        now[0]=601
        with self.assertRaises(ValueError):c.finish(q["state"][0],"code")
