import unittest
from av_timeline import plan
class TimelineTests(unittest.TestCase):
    def test_measured_shots(self):
        report={"duration_seconds":13,"scenes":[{"scene":1,"duration_seconds":13,"start_seconds":0,"end_seconds":13,"narration":"Example"}]}
        r=plan(report,[{"narration":"Example","visual_prompt":"Chart"}])
        self.assertEqual(len(r["shots"]),3)
        self.assertEqual(r["shots"][-1]["end_seconds"],13)
        self.assertEqual(r["shots"][0]["end_seconds"],r["shots"][1]["start_seconds"])
        with self.assertRaises(ValueError):plan(report,[{"narration":"Changed"}])
