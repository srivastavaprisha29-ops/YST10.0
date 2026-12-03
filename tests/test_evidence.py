import unittest
from evidence import crossref,openalex,normalize,discover

class EvidenceTests(unittest.TestCase):
    def test_crossref(self):
        rows=crossref("test",2,"agent",lambda u,a:{"message":{"items":[{"DOI":"10.1/ABC","title":["Paper"]}]}})
        self.assertEqual(rows[0]["url"],"https://doi.org/10.1/abc")
        self.assertEqual(rows[0]["evidence_scope"],"metadata_only")
    def test_openalex(self):
        rows=openalex("test",2,"agent",lambda u,a:{"results":[{"id":"https://openalex.org/W1","display_name":"Paper"}]})
        self.assertEqual(len(rows),1)
    def test_dedup(self):
        rows=normalize([{"url":"https://doi.org/10.1/ABC","title":"Paper","provider":"a"},{"url":"https://dx.doi.org/10.1/abc","title":"Paper","provider":"b"}])
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["providers"],["a","b"])
    def test_partial_failure(self):
        def fail(*args): raise OSError("offline")
        report=discover("test",2,"agent",{"bad":fail,"good":lambda *a:[{"url":"https://example.org/a","title":"A","provider":"good"}]})
        self.assertFalse(report["complete"])
        self.assertEqual(len(report["sources"]),1)
        self.assertIn("bad",report["provider_errors"])
    def test_invalid_url(self):
        with self.assertRaises(ValueError): normalize([{"url":"file:///etc/passwd","title":"A"}])
