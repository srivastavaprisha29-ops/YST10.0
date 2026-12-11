import unittest
from channel_analytics import report
class AnalyticsTests(unittest.TestCase):
    def test_empty(self):
        def fetch(req):
            self.assertEqual(req.get_header("Authorization"),"Bearer fixture")
            return {"columnHeaders":[{"name":x} for x in "day,views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost".split(",")],"rows":[]}
        self.assertEqual(report("fixture","2020-01-01","2020-01-02",fetch)["rows"],[])
    def test_missing_token(self):
        with self.assertRaises(ValueError):report("","2020-01-01","2020-01-02")
