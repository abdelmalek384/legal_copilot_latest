import json
import unittest
from tools.research_providers import ResearchProvider, offline_answer

class FakeResponse:
    def __init__(self, body): self.body=json.dumps(body).encode()
    def read(self, limit): return self.body

class ProviderTests(unittest.TestCase):
    def test_claude_gemini_local_shapes_with_mock_transport(self):
        samples={"claude":{"content":[{"text":"answer"}]},"gemini":{"candidates":[{"content":{"parts":[{"text":"answer"}]}}]},"local":{"choices":[{"message":{"content":"answer"}}]}}
        for name,endpoint in (("claude","https://api.anthropic.com/v1/messages"),("gemini","https://generativelanguage.googleapis.com/v1beta/models/x:generateContent"),("local","http://127.0.0.1:11434/v1/chat/completions")):
            result=ResearchProvider(name,endpoint,"fictional-model","secret").answer("fictional prompt",opener=lambda *a,**k:FakeResponse(samples[name]))
            self.assertEqual(result,"answer")
    def test_offline_fallback_does_not_invoke_provider(self):
        self.assertEqual(offline_answer(lambda q:[{"source":"fictional"}],"question"),{"mode":"offline","sources":[{"source":"fictional"}],"answer":None})

if __name__=='__main__': unittest.main()
