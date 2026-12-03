"""Explicitly enabled JSON model adapters. No implicit paid fallback."""
import json
import os
import urllib.request
from dataclasses import dataclass
from grounded_planner import generate_json

@dataclass(frozen=True)
class Model:
    provider: str
    name: str
    tasks: tuple
    context_tokens: int
    priority: int=0
    enabled: bool=False

def select(models,task,required_tokens,allow_remote=False):
    candidates=[m for m in models if m.enabled and task in m.tasks and m.context_tokens>=required_tokens and (m.provider=="ollama" or allow_remote)]
    if not candidates: raise ValueError("No enabled compatible model")
    return max(candidates,key=lambda m:m.priority)

def post(url,headers,payload):
    req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json",**headers})
    with urllib.request.urlopen(req,timeout=120) as response:
        raw=response.read(4_000_001)
    if len(raw)>4_000_000: raise ValueError("Model response too large")
    return json.loads(raw)

def generate(prompt,model,*,allow_remote=False,transport=post,local=generate_json,env=None):
    if not model.enabled: raise PermissionError("Model not enabled")
    if not isinstance(prompt,str) or not prompt.strip() or len(prompt)>500000: raise ValueError("Invalid prompt")
    if model.provider=="ollama": result=local(prompt,model.name)
    else:
        if not allow_remote: raise PermissionError("Remote inference not approved")
        env=os.environ if env is None else env
        p=model.provider
        if p in ("openai","huggingface"):
            key=env.get("OPENAI_API_KEY" if p=="openai" else "HF_TOKEN")
            if not key: raise ValueError("Missing provider credential")
            url="https://api.openai.com/v1/chat/completions" if p=="openai" else "https://router.huggingface.co/v1/chat/completions"
            body={"model":model.name,"messages":[{"role":"user","content":prompt+"\nReturn a JSON object only."}]}
            if p=="openai": body["response_format"]={"type":"json_object"}
            raw=transport(url,{"Authorization":"Bearer "+key},body)
            result=json.loads(raw["choices"][0]["message"]["content"])
        elif p=="anthropic":
            key=env.get("ANTHROPIC_API_KEY")
            if not key: raise ValueError("Missing provider credential")
            raw=transport("https://api.anthropic.com/v1/messages",{"x-api-key":key,"anthropic-version":"2023-06-01"},{"model":model.name,"max_tokens":4096,"messages":[{"role":"user","content":prompt+"\nReturn a JSON object only."}]})
            result=json.loads("".join(x["text"] for x in raw["content"] if x["type"]=="text"))
        elif p=="gemini":
            import re
            if not re.fullmatch("[A-Za-z0-9._-]+",model.name): raise ValueError("Invalid model ID")
            key=env.get("GEMINI_API_KEY")
            if not key: raise ValueError("Missing provider credential")
            raw=transport("https://generativelanguage.googleapis.com/v1beta/models/"+model.name+":generateContent",{"x-goog-api-key":key},{"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json"}})
            result=json.loads("".join(x["text"] for x in raw["candidates"][0]["content"]["parts"] if "text" in x))
        else: raise ValueError("Unknown provider")
    if not isinstance(result,dict): raise ValueError("Expected JSON object")
    return result

def bind(model,**options):
    return lambda prompt,ignored_model_name: generate(prompt,model,**options)
