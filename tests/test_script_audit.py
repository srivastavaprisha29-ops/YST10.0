import unittest
from script_audit import audit,propose
from statistics_evidence import fingerprint
class AuditTests(unittest.TestCase):
    def fixture(self):
        s={"country":"IND","indicator":"X","source_url":"https://example.org","observations":[{"year":2020,"value":"25","unit":"percent"}]}
        s["sha256"]=fingerprint(s)
        return {"a":s}
    def binding(self):
        return {"start":0,"end":3,"series_id":"a","country":"IND","indicator":"X","year":2020,"unit":"percent"}
    def test_match(self):
        r=audit("25% growth",[self.binding()],self.fixture())
        self.assertEqual(r["claims"][0]["status"],"exact_match")
        self.assertFalse(r["publication_ready"])
    def test_mismatch(self):
        self.assertEqual(audit("26% growth",[self.binding()],self.fixture())["claims"][0]["status"],"mismatch")
    def test_unbound(self):
        self.assertEqual(audit("25% in 2020",[],self.fixture())["unresolved_count"],2)
    def test_unknown_unit(self):
        s=self.fixture();s["a"]["observations"][0]["unit"]=None;s["a"]["sha256"]=fingerprint(s["a"])
        self.assertEqual(audit("25% growth",[self.binding()],s)["claims"][0]["status"],"unit_unverified")
    def test_propose(self):
        r=propose("25% growth",self.fixture(),lambda p,m:{"bindings":[self.binding()]},"fixture")
        self.assertEqual(r["unresolved_count"],0)
