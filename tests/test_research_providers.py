import json
import unittest
from app import _safe_llm_endpoint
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
    def test_endpoint_rejects_credentials_query_and_non_loopback_http(self):
        self.assertFalse(_safe_llm_endpoint("https://user:secret@example.test/v1"))
        self.assertFalse(_safe_llm_endpoint("https://example.test/v1?key=secret"))
        self.assertFalse(_safe_llm_endpoint("http://example.test/v1"))
        self.assertTrue(_safe_llm_endpoint("http://127.0.0.1:11434/v1"))

    def test_provider_requires_explicit_transport_and_redacts_repr(self):
        provider = ResearchProvider("claude","https://api.anthropic.com/v1/messages","fixture","fixture-secret")
        self.assertNotIn("fixture-secret",repr(provider))
        with self.assertRaisesRegex(ValueError, "transport"):
            provider.answer("fixture")
        response = FakeResponse({})
        response.body = b" " * 2_000_001
        with self.assertRaisesRegex(ValueError,"too large"):
            provider.answer("fixture",opener=lambda *a,**k:response)

if __name__=='__main__': unittest.main()
