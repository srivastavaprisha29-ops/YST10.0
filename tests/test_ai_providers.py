import unittest
from ai_providers import Model,select,generate,bind
class ProviderTests(unittest.TestCase):
    def test_select(self):
        a=Model("ollama","local",("research",),8192,1,True)
        b=Model("openai","remote",("research",),8192,2,True)
        self.assertEqual(select([a,b],"research",100),a)
        self.assertEqual(select([a,b],"research",100,True),b)
    def test_remote_gate(self):
        m=Model("openai","remote",(),8192,enabled=True)
        with self.assertRaises(PermissionError): generate("test",m)
    def test_adapters(self):
        fixtures={"openai":({"OPENAI_API_KEY":"fixture"},{"choices":[{"message":{"content":"{}"}}]}),"huggingface":({"HF_TOKEN":"fixture"},{"choices":[{"message":{"content":"{}"}}]}),"anthropic":({"ANTHROPIC_API_KEY":"fixture"},{"content":[{"type":"text","text":"{}"}]}),"gemini":({"GEMINI_API_KEY":"fixture"},{"candidates":[{"content":{"parts":[{"text":"{}"}]}}]})}
        for p,(env,response) in fixtures.items():
            m=Model(p,"fixture",(),8192,enabled=True)
            self.assertEqual(generate("test",m,allow_remote=True,env=env,transport=lambda u,h,b:response),{})
    def test_local_binding(self):
        m=Model("ollama","local",(),8192,enabled=True)
        self.assertEqual(bind(m,local=lambda p,n:{"model":n})("test","ignored"),{"model":"local"})
