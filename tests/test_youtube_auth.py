import unittest
from youtube_auth import TokenProvider
class TokenTests(unittest.TestCase):
    def test_refresh(self):
        now=[0];calls=[]
        def fetch(req):
            calls.append(req)
            return {"access_token":"fixture","expires_in":120,"token_type":"Bearer"}
        p=TokenProvider({"YST_YOUTUBE_CLIENT_ID":"id","YST_YOUTUBE_CLIENT_SECRET":"secret","YST_YOUTUBE_REFRESH_TOKEN":"refresh"},fetch,lambda:now[0])
        self.assertEqual(p.access(),"fixture")
        self.assertEqual(p.access(),"fixture")
        self.assertEqual(len(calls),1)
        now[0]=61
        p.access()
        self.assertEqual(len(calls),2)
    def test_incomplete(self):
        with self.assertRaises(ValueError):TokenProvider({"YST_YOUTUBE_CLIENT_ID":"id"}).access()
    def test_unconfigured(self):
        self.assertEqual(TokenProvider({}).access(),"")
