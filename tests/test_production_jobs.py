import tempfile
import unittest
from pathlib import Path
from production_jobs import Queue
class JobTests(unittest.TestCase):
    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"jobs.db"
            q=Queue(path)
            j=q.submit({"id":"p","revision":1},"research",{"topic":"test"})
            self.assertEqual(j["status"],"queued")
            self.assertTrue(Queue(path).work_once({"research":lambda j:{"ok":True}}))
            self.assertEqual(q.get(j["id"])["result"],{"ok":True})
            self.assertFalse(q.work_once({}))
    def test_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            q=Queue(Path(tmp)/"jobs.db")
            j=q.submit({"id":"p","revision":2},"draft",{})
            q.claim()
            self.assertEqual(q.recover(),1)
            self.assertTrue(q.retry(j["id"]))
            self.assertTrue(q.work_once({"draft":lambda j:1/0}))
            self.assertEqual(q.get(j["id"])["status"],"failed")
