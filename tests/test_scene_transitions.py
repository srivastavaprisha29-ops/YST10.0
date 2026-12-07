import unittest
from av_timeline import scene_filter
class TransitionTests(unittest.TestCase):
    def test_edges(self):
        self.assertNotIn("fade=",scene_filter(1,1,1,"fade"))
        self.assertNotIn("fade=t=in",scene_filter(1,1,2,"fade"))
        self.assertIn("fade=t=out:st=0.750000:d=0.250000",scene_filter(1,1,2,"fade"))
        self.assertNotIn("fade=t=out",scene_filter(1,2,2,"fade"))
        self.assertNotIn("fade=",scene_filter(1,1,2,"cut"))
        with self.assertRaises(ValueError):scene_filter(1,1,2,"unknown")
