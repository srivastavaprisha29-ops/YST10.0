import unittest
from ai_tools import run,calculate
class ToolTests(unittest.TestCase):
    def test_calculation(self):
        self.assertEqual(calculate("percent_change",["100","125"])["value"],"25.00")
    def test_loop(self):
        replies=iter([{"tool":"calculate","arguments":{"operation":"add","operands":["2","3"]}},{"answer":"5","evidence_ids":["tool-1"]}])
        r=run("Sum","",generate=lambda p,m:next(replies),tools={"calculate":calculate})
        self.assertEqual(r["tool_results"][0]["result"]["value"],"5")
        self.assertFalse(r["publication_ready"])
    def test_unknown(self):
        with self.assertRaises(ValueError): run("Topic","",generate=lambda p,m:{"tool":"shell","arguments":{}})
    def test_fake_reference(self):
        with self.assertRaises(ValueError): run("Topic","",generate=lambda p,m:{"answer":"Fact","evidence_ids":["fake"]})
    def test_budget(self):
        r=run("Topic","",generate=lambda p,m:{"tool":"calculate","arguments":{"operation":"divide","operands":["1","0"]}},tools={"calculate":calculate},max_calls=1)
        self.assertEqual(r["status"],"budget_exhausted")
        self.assertEqual(r["tool_results"][0]["status"],"error")
