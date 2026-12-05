import tempfile
import unittest
from pathlib import Path
from local_worker import ownership
from production_jobs import Queue
class WorkerTests(unittest.TestCase):
    def test_exclusive_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"db.sqlite"
            q=Queue(path)
            j=q.submit({"id":"p","revision":1},"video",{})
            with ownership(path):
                q.claim()
                with self.assertRaises(RuntimeError):
                    with ownership(path):pass
            with ownership(path):
                self.assertEqual(q.recover(),1)
                self.assertEqual(q.get(j["id"])["status"],"failed")
                self.assertTrue(q.retry(j["id"]))
                self.assertEqual(q.claim()["id"],j["id"])
