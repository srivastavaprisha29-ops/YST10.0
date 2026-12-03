import unittest
from render_acceptance import assess

class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.probe={"streams":[{"codec_type":"video","codec_name":"h264","width":1280,"height":720},{"codec_type":"audio","codec_name":"aac"}],"format":{"duration":"2.1"}}
        self.captions="1\n00:00:00,000 --> 00:00:01,000\nFirst\n\n2\n00:00:01,000 --> 00:00:02,000\nSecond"
    def test_pass(self):
        self.assertTrue(assess(self.probe,self.captions,2)["passed"])
    def test_missing_audio(self):
        self.probe["streams"].pop()
        with self.assertRaises(ValueError): assess(self.probe,self.captions,2)
    def test_overlap(self):
        with self.assertRaises(ValueError): assess(self.probe,self.captions.replace("00:00:01,000 --> 00:00:02,000","00:00:00,900 --> 00:00:02,000"),2)
    def test_duration(self):
        self.probe["format"]["duration"]="8"
        with self.assertRaises(ValueError): assess(self.probe,self.captions,2)
    def test_count(self):
        with self.assertRaises(ValueError): assess(self.probe,self.captions,3)
