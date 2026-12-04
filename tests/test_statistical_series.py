import unittest
from statistical_series import imf,calculate,discrepancies
class SeriesTests(unittest.TestCase):
    def series(self,values):
        return imf("IND","NGDPD",2020,2022,lambda u:{"values":{"NGDPD":{"IND":values}}})
    def test_calculations(self):
        s=self.series({"2020":100,"2021":110,"2022":121})
        self.assertEqual(float(calculate(s,"cagr",2020,2022)["value"]),10)
        self.assertEqual(float(calculate(s,"percent_change",2020,2022)["value"]),21)
    def test_missing(self):
        with self.assertRaises(ValueError): calculate(self.series({"2020":100,"2022":121}),"mean",2020,2022)
    def test_discrepancy(self):
        a=self.series({"2020":100});b=self.series({"2020":120})
        r=discrepancies(a,b,metric_mapping={"left":"NGDPD","right":"NGDPD","unit":"fixture","review_evidence":"fixture"})
        self.assertEqual(r["comparisons"][0]["status"],"discrepancy")
        self.assertFalse(r["comparability_verified"])
    def test_mapping_required(self):
        a=self.series({"2020":100})
        with self.assertRaises(ValueError): discrepancies(a,a,metric_mapping={})
