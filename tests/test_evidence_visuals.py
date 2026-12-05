import unittest
from statistics_evidence import fingerprint
from evidence_visuals import select,artwork
class EvidenceVisualTests(unittest.TestCase):
    def test_exact_only(self):
        s={"country":"IND","indicator":"TEST","provider":"Fixture","source_url":"https://example.org","observations":[{"year":2020,"value":"42","unit":"people"}]}
        key=fingerprint(s);s["sha256"]=key
        script="There are 42 people."
        report={"script":script,"series":{key:s},"audit":{"claims":[{"status":"exact_match","start":10,"end":12,"literal":"42","year":2020,"series_sha256":key}]}}
        charts=select(script,report)
        self.assertEqual(len(charts),1)
        self.assertEqual(artwork(charts[0]).size,(1280,720))
        self.assertEqual(select(script+" Edited.",report),[])
        s["observations"][0]["value"]="43"
        self.assertEqual(select(script,report),[])
