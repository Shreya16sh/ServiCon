import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

from django.conf import settings

PROVIDER = "groq"            
API_KEY = ""                
MODEL = "openai/gpt-oss-120b"                 


PROVIDERS = {
    "groq": ("https://api.groq.com/openai/v1/chat/completions", "llama-3.3-70b-versatile"),
    "openai": ("https://api.openai.com/v1/chat/completions", "gpt-4o-mini"),
    "openrouter": ("https://openrouter.ai/api/v1/chat/completions", "meta-llama/llama-3.3-70b-instruct"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", None),
}

last_error = ""


def _provider():
    return (os.environ.get("AI_PROVIDER") or PROVIDER).lower()


def _key():
    key = os.environ.get("AI_API_KEY") or API_KEY
    if not key and _provider() == "gemini":
        key = settings.GEMINI_API_KEY         
    return (key or "").strip().strip('"').strip("'")


def _model():
    default = PROVIDERS[_provider()][1] or settings.GEMINI_MODEL
    return os.environ.get("AI_MODEL") or MODEL or default


def is_configured():
    return _provider() in PROVIDERS and bool(_key())

def _post(url, headers, body, timeout):
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ServiCon/1.0", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)

def _call(prompt, system, json_mode, timeout):
    provider, model, key = _provider(), _model(), _key()
    url = PROVIDERS[provider][0]
    if provider == "gemini":
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        if json_mode:
            body["generationConfig"] = {"responseMimeType": "application/json"}
        data = _post(url.format(model=model), {"x-goog-api-key": key}, body, timeout)
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    # OpenAI-compatible providers (groq, openai, openrouter)
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    body = {"model": model, "messages": messages, "temperature": 0.4}
    if json_mode and provider in ("groq", "openai"):
        body["response_format"] = {"type": "json_object"}
    data = _post(url, {"Authorization": "Bearer " + key}, body, timeout)
    return data["choices"][0]["message"]["content"].strip()


def generate(prompt, system=None, json_mode=False, timeout=20, retries=2):
    global last_error
    if not is_configured():
        last_error = "No API key set (or unknown provider)"
        return None
    for attempt in range(retries + 1):
        try:
            text = _call(prompt, system, json_mode, timeout)
            last_error = ""
            return text
        except urllib.error.HTTPError as e:
            last_error = f"{_provider()}/{_model()}: HTTP {e.code} {e.read().decode()[:250]}"
            if settings.DEBUG:
                print("[ai]", last_error, file=sys.stderr)
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(1.5 * (attempt + 1))        # busy or rate-limited: wait and retry
                continue
            return None                                # bad key / bad model: retrying won't help
        except Exception as e:
            last_error = f"{_provider()}/{_model()}: {e}"
            if settings.DEBUG:
                print("[ai]", last_error, file=sys.stderr)
            return None
    return None


def generate_json(prompt, system=None):
    text = generate(prompt, system, json_mode=True)
    if not text:
        return None
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    try:
        return json.loads(text)
    except ValueError:
        return None