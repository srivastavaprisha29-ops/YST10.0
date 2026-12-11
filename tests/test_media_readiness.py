import unittest
from media_readiness import report
class ReadinessTests(unittest.TestCase):
    def test_missing(self):
        r=report({})
        self.assertEqual(r["voice"]["status"],"not_configured")
        self.assertEqual(r["visual"]["status"],"not_configured")
        self.assertFalse(r["generation_verified"])
    def test_bad_paths(self):
        r=report({"YST_VOICE_CONFIG":"/nonexistent/voice.json","YST_VISUAL_CONFIG":"/nonexistent/visual.json"})
        self.assertEqual(r["voice"]["status"],"configuration_or_service_error")
        self.assertEqual(r["visual"]["status"],"configuration_or_service_error")
