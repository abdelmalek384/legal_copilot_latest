"""Provider-neutral optional research adapters. Callers must gate external consent."""
from __future__ import annotations
import json
import urllib.request
from dataclasses import dataclass, field
from typing import Callable


@dataclass(frozen=True)
class ResearchProvider:
    name: str
    endpoint: str
    model: str
    key: str = field(default="", repr=False)
    local: bool = False

    def answer(self, prompt: str, *, system_instruction: str = "",
               opener: Callable | None = None, timeout: float = 30) -> str:
        if not prompt or len(prompt) > 100_000:
            raise ValueError("invalid research prompt")
        if self.name == "claude":
            body = {"model": self.model, "max_tokens": 2048, "messages": [{"role":"user","content":prompt}]}
            if system_instruction:
                body["system"] = system_instruction
            headers = {"x-api-key": self.key, "anthropic-version":"2023-06-01"}
        elif self.name == "gemini":
            body = {"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"temperature":0}}
            if system_instruction:
                body["systemInstruction"] = {"parts": [{"text": system_instruction}]}
            headers = {"x-goog-api-key":self.key}
        elif self.name == "local":
            body = {"model":self.model,"messages":[{"role":"user","content":prompt}],"stream":False}
            if system_instruction:
                body["messages"].insert(0, {"role": "system", "content": system_instruction})
            headers = {}
        else:
            raise ValueError("unsupported provider")
        req=urllib.request.Request(self.endpoint,json.dumps(body).encode(),{"Content-Type":"application/json",**headers})
        if opener is None:
            raise ValueError("approved provider transport required")
        response = opener(req, timeout=timeout)
        try:
            payload = response.read(2_000_001)
            if len(payload) > 2_000_000:
                raise ValueError("provider response too large")
            data = json.loads(payload)
        finally:
            if hasattr(response, "close"):
                response.close()
        if self.name == "claude": text=data["content"][0]["text"]
        elif self.name == "gemini": text=data["candidates"][0]["content"]["parts"][0]["text"]
        else: text=data["choices"][0]["message"]["content"]
        if not isinstance(text,str) or not text.strip(): raise ValueError("provider returned no answer")
        return text[:100_000]


def offline_answer(search, query: str):
    """No provider configured: retain source-only retrieval behavior."""
    return {"mode":"offline","sources":search(query),"answer":None}
