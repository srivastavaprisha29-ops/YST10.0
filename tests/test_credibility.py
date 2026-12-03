import unittest
from datetime import date
from evidence import normalize
from credibility import assess_source,assess_claim

class CredibilityTests(unittest.TestCase):
    def setUp(self):
        self.day=date(2026,12,3)
        self.sources=normalize([{"title":"A","url":"https://example.org/a","excerpt":"A measured result."},{"title":"B","url":"https://example.net/b","excerpt":"A different result."}])
        self.claim={"text":"A result","evidence":[{"source_id":self.sources[0]["id"],"quote":"A measured result.","stance":"supports"}]}
    def test_candidate_not_truth(self):
        r=assess_claim(self.claim,self.sources,self.day)
        self.assertEqual(r["status"],"review_required")
        self.assertFalse(r["truth_verified"])
    def test_invented_quote(self):
        self.claim["evidence"][0]["quote"]="Invented"
        self.assertEqual(assess_claim(self.claim,self.sources,self.day)["status"],"insufficient_evidence")
    def test_tampered(self):
        self.sources[0]["excerpt"]="Changed"
        self.assertIn("hash_mismatch",assess_source(self.sources[0],self.day)["flags"])
    def test_metadata(self):
        s=normalize([{"title":"Paper","url":"https://doi.org/10.1/a"}])[0]
        self.assertFalse(assess_source(s,self.day)["eligible_for_review"])
    def test_conflict(self):
        self.claim["evidence"].append({"source_id":self.sources[1]["id"],"quote":"A different result.","stance":"contradicts"})
        self.assertEqual(assess_claim(self.claim,self.sources,self.day)["status"],"conflicting_candidates")
    def test_future_date(self):
        self.sources[0]["published_date"]="2027-01-01"
        self.assertFalse(assess_source(self.sources[0],self.day)["eligible_for_review"])
    def test_unknown_source(self):
        self.claim["evidence"][0]["source_id"]="missing"
        with self.assertRaises(ValueError): assess_claim(self.claim,self.sources,self.day)
