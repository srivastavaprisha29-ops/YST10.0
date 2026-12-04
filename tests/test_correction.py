import unittest
from correction import statistical_sources,improve
from statistics_evidence import fingerprint
from script_audit import audit
class CorrectionTests(unittest.TestCase):
    def series(self):
        s={"country":"IND","indicator":"X","provider":"fixture","source_url":"https://example.org","observations":[{"year":2020,"value":"25","unit":"percent"}]}
        s["sha256"]=fingerprint(s)
        return {s["sha256"]:s}
    def test_excerpt(self):
        self.assertIn("25 | percent",statistical_sources(self.series())[0]["excerpt"])
    def test_candidate(self):
        s=self.series()
        responses=iter([{"script":"25% growth"},{"bindings":[{"start":0,"end":3,"series_id":next(iter(s)),"country":"IND","indicator":"X","year":2020,"unit":"percent"}]}])
        r=improve("26% growth",audit("26% growth",[],{}),s,lambda *a:next(responses),"fixture")
        self.assertEqual(r["candidate"]["audit"]["unresolved_count"],0)
        self.assertFalse(r["publication_ready"])
    def test_no_evidence(self):
        self.assertIsNone(improve("26%",audit("26%",[],{}),{},None,"fixture")["candidate"])
