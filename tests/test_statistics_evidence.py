import unittest
from statistics_evidence import world_bank,compare,chart_data
class StatsTests(unittest.TestCase):
    def fixture(self,url):
        return [{"pages":1},[{"date":"2020","indicator":{"id":"SP.POP.TOTL","value":"Population"},"country":{"id":"IN","value":"India"},"countryiso3code":"IND","value":123,"unit":""}]]
    def test_exact(self):
        s=world_bank("IND","SP.POP.TOTL",2020,2020,self.fixture)
        self.assertEqual(compare(s,2020,123)["status"],"exact_match")
        self.assertEqual(compare(s,2020,124)["status"],"mismatch")
        self.assertEqual(chart_data(s,"people")["values"],["123"])
    def test_missing(self):
        s=world_bank("IND","SP.POP.TOTL",2020,2021,self.fixture)
        self.assertEqual(compare(s,2021,0)["status"],"missing")
        with self.assertRaises(ValueError): chart_data(s,"people")
    def test_tamper(self):
        s=world_bank("IND","SP.POP.TOTL",2020,2020,self.fixture)
        s["observations"][0]["value"]="999"
        with self.assertRaises(ValueError): compare(s,2020,999)
