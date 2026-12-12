"""Configurable chat and embedding clients for the products module.

Fetch operations do not import this module. Provider, model, embedding
provider, embedding model, base URL, and the environment-variable name of
the API key come from a JSON file, then environment variables, then CLI
overrides. Nothing here hardcodes a model, and API keys are read from the
named environment variable at call time.

Supported chat providers:
- ``openai-compatible`` (OpenRouter, OpenAI, Ollama, or any other base URL)
- ``gemini``
- ``anthropic``
- ``fake`` (tests only; no network and no API key)

Embeddings use ``openai-compatible``, ``gemini``, or ``fake``. The Anthropic
adapter does not invent an embeddings endpoint.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

_ALIASES = {
    "openrouter": "openai-compatible",
    "openai": "openai-compatible",
    "ollama": "openai-compatible",
    "openai-compatible": "openai-compatible",
    "gemini": "gemini",
    "google": "gemini",
    "anthropic": "anthropic",
    "claude": "anthropic",
    "fake": "fake",
}

_ENV_FIELDS = {
    "provider": "WM_AI_PROVIDER",
    "model": "WM_AI_MODEL",
    "embedding_provider": "WM_AI_EMBEDDING_PROVIDER",
    "embedding_model": "WM_AI_EMBEDDING_MODEL",
    "base_url": "WM_AI_BASE_URL",
    "api_key_env": "WM_AI_API_KEY_ENV",
    "embedding_base_url": "WM_AI_EMBEDDING_BASE_URL",
    "embedding_api_key_env": "WM_AI_EMBEDDING_API_KEY_ENV",
}


class AIError(RuntimeError):
    pass


@dataclass
class AISettings:
    provider: str = ""
    model: str = ""
    embedding_provider: str = ""
    embedding_model: str = ""
    base_url: str = ""
    api_key_env: str = ""
    embedding_base_url: str = ""
    embedding_api_key_env: str = ""

    def normalized(self) -> AISettings:
        provider = _ALIASES.get(self.provider.strip().lower(), self.provider.strip().lower())
        embedding = self.embedding_provider.strip().lower()
        embedding = _ALIASES.get(embedding, embedding)
        return AISettings(
            provider=provider,
            model=self.model.strip(),
            embedding_provider=embedding,
            embedding_model=self.embedding_model.strip(),
            base_url=self.base_url.strip().rstrip("/"),
            api_key_env=self.api_key_env.strip(),
            embedding_base_url=self.embedding_base_url.strip().rstrip("/"),
            embedding_api_key_env=self.embedding_api_key_env.strip(),
        )


@dataclass
class AIText:
    text: str
    provider: str
    model: str
    raw: dict


def load_settings(
    config_path: str | Path | None,
    env: dict[str, str] | None = None,
    overrides: dict[str, str] | None = None,
) -> AISettings:
    """File values, then non-empty environment variables, then non-empty overrides."""
    source = env if env is not None else os.environ
    data: dict[str, str] = {}
    path = Path(config_path) if config_path else None
    if path and path.is_file():
        loaded = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            raise AIError(f"AI config {path} must be a JSON object")
        for field in _ENV_FIELDS:
            if field in loaded and loaded[field] is not None:
                data[field] = str(loaded[field])
    for field, name in _ENV_FIELDS.items():
        value = str(source.get(name, "")).strip()
        if value:
            data[field] = value
    for field, value in (overrides or {}).items():
        if value is not None and str(value).strip():
            data[field] = str(value).strip()
    return AISettings(**{field: data.get(field, "") for field in _ENV_FIELDS}).normalized()


class AIClient:
    def __init__(self, settings: AISettings, env: dict[str, str] | None = None) -> None:
        self.settings = settings.normalized()
        self._env = env if env is not None else os.environ

    def chat_gap(self) -> str:
        settings = self.settings
        if not settings.provider:
            return "AI provider is not set"
        if not settings.model:
            return "AI model is not set"
        if settings.provider == "fake":
            return ""
        if settings.provider not in {"openai-compatible", "gemini", "anthropic"}:
            return f"AI provider {settings.provider!r} is not supported"
        if settings.provider == "openai-compatible" and not settings.base_url:
            return "AI base URL is not set"
        key_name = settings.api_key_env or _default_key_env(settings.provider)
        if not str(self._env.get(key_name, "")).strip():
            return f"API key environment variable {key_name} is empty"
        return ""

    def embedding_gap(self) -> str:
        settings = self.settings
        if not settings.embedding_provider:
            return "embedding provider is not set"
        if not settings.embedding_model:
            return "embedding model is not set"
        if settings.embedding_provider == "anthropic":
            return "the Anthropic adapter has no embeddings endpoint; set embedding_provider to openai-compatible or gemini"
        if settings.embedding_provider == "fake":
            return ""
        if settings.embedding_provider not in {"openai-compatible", "gemini"}:
            return f"embedding provider {settings.embedding_provider!r} is not supported"
        if settings.embedding_provider == "openai-compatible":
            base = settings.embedding_base_url or settings.base_url
            if not base:
                return "embedding base URL is not set"
        key_name = settings.embedding_api_key_env or settings.api_key_env or _default_key_env(settings.embedding_provider)
        if not str(self._env.get(key_name, "")).strip():
            return f"API key environment variable {key_name} is empty"
        return ""

    def chat_ready(self) -> bool:
        return self.chat_gap() == ""

    def embedding_ready(self) -> bool:
        return self.embedding_gap() == ""

    def complete_json(self, *, task: str, system: str, user: str) -> AIText:
        gap = self.chat_gap()
        if gap:
            raise AIError(gap)
        settings = self.settings
        if settings.provider == "fake":
            payload = _fake_json(task, user)
            return AIText(
                text=json.dumps(payload),
                provider="fake",
                model=settings.model,
                raw={"fake": True, "task": task, "payload": payload},
            )
        if settings.provider == "openai-compatible":
            raw = _post_json(
                settings.base_url + "/chat/completions",
                {
                    "model": settings.model,
                    "temperature": 0,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                },
                {"Authorization": f"Bearer {_key(self._env, settings.api_key_env)}"},
            )
            text = raw["choices"][0]["message"]["content"]
            return AIText(text=text, provider="openai-compatible", model=settings.model, raw={"id": raw.get("id")})
        if settings.provider == "gemini":
            key = _key(self._env, settings.api_key_env or "GEMINI_API_KEY")
            raw = _post_json(
                f"https://generativelanguage.googleapis.com/v1beta/models/{settings.model}:generateContent",
                {
                    "systemInstruction": {"parts": [{"text": system}]},
                    "contents": [{"role": "user", "parts": [{"text": user}]}],
                    "generationConfig": {"temperature": 0},
                },
                {"x-goog-api-key": key},
            )
            parts = raw["candidates"][0]["content"]["parts"]
            text = "".join(part.get("text", "") for part in parts)
            return AIText(text=text, provider="gemini", model=settings.model, raw={})
        if settings.provider == "anthropic":
            key = _key(self._env, settings.api_key_env or "ANTHROPIC_API_KEY")
            raw = _post_json(
                "https://api.anthropic.com/v1/messages",
                {
                    "model": settings.model,
                    "max_tokens": 1200,
                    "temperature": 0,
                    "system": system,
                    "messages": [{"role": "user", "content": user}],
                },
                {"x-api-key": key, "anthropic-version": "2023-06-01"},
            )
            text = "".join(block.get("text", "") for block in raw.get("content", []) if block.get("type") == "text")
            return AIText(text=text, provider="anthropic", model=settings.model, raw={"id": raw.get("id")})
        raise AIError(f"AI provider {settings.provider!r} is not supported")

    def embed(self, texts: list[str]) -> tuple[list[list[float]], str, str]:
        gap = self.embedding_gap()
        if gap:
            raise AIError(gap)
        settings = self.settings
        provider = settings.embedding_provider
        model = settings.embedding_model
        if provider == "fake":
            return [_fake_vector(text) for text in texts], "fake", model
        if provider == "openai-compatible":
            base = settings.embedding_base_url or settings.base_url
            key_name = settings.embedding_api_key_env or settings.api_key_env
            raw = _post_json(
                base + "/embeddings",
                {"model": model, "input": texts},
                {"Authorization": f"Bearer {_key(self._env, key_name)}"},
            )
            ordered = sorted(raw["data"], key=lambda item: item.get("index", 0))
            return [item["embedding"] for item in ordered], "openai-compatible", model
        if provider == "gemini":
            key_name = settings.embedding_api_key_env or settings.api_key_env or "GEMINI_API_KEY"
            key = _key(self._env, key_name)
            vectors = []
            for text in texts:
                raw = _post_json(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:embedContent",
                    {"content": {"parts": [{"text": text}]}},
                    {"x-goog-api-key": key},
                )
                vectors.append(raw["embedding"]["values"])
            return vectors, "gemini", model
        raise AIError(gap or f"embedding provider {provider!r} is not supported")


def parse_json_content(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned[: cleaned.rfind("```")]
    value = json.loads(cleaned)
    if not isinstance(value, dict):
        raise AIError("model JSON was not an object")
    return value


def _default_key_env(provider: str) -> str:
    if provider == "gemini":
        return "GEMINI_API_KEY"
    if provider == "anthropic":
        return "ANTHROPIC_API_KEY"
    return "OPENAI_API_KEY"


def _key(env: dict, name: str) -> str:
    value = str(env.get(name, "")).strip()
    if not value:
        raise AIError(f"API key environment variable {name} is empty")
    return value


def _post_json(url: str, payload: dict, headers: dict[str, str]) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            body = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read()[:300].decode("utf-8", errors="replace")
        raise AIError(f"HTTP {exc.code} from AI provider: {detail}") from exc
    except urllib.error.URLError as exc:
        raise AIError(f"AI provider request failed: {exc.reason}") from exc
    parsed = json.loads(body.decode("utf-8"))
    if not isinstance(parsed, dict):
        raise AIError("AI provider returned a non-object JSON body")
    return parsed


def _fake_json(task: str, user: str) -> dict:
    """Deterministic test double. The text is marked fake and is not a model essay."""
    if task == "classify":
        return {
            "category": "economic",
            "subcategory": "fake-provider",
            "severity": "SEVERITY_LEVEL_LOW",
            "confidence": 0.42,
            "analysis": "fake-provider",
            "entities": ["fake-provider"],
        }
    if task == "summarize":
        return {"summary": "fake-provider summary", "tokens": 3}
    if task == "brief":
        return {
            "brief": "fake-provider brief",
            "situationRecap": "fake-provider recap",
            "keyDevelopments": ["fake-provider development"],
            "riskOutlook": "fake-provider outlook",
            "regimeTrajectory": "fake-provider trajectory",
        }
    if task == "situation":
        return {"analysis": "fake-provider analysis"}
    if task == "implications":
        return {
            "cards": [
                {
                    "title": "fake-provider card",
                    "name": "local-analogue",
                    "ticker": "",
                    "direction": "uncertain",
                    "timeframe": "unspecified",
                    "confidence": 0.2,
                    "driver": "fake-provider",
                    "narrative": "fake-provider narrative",
                    "transmissionChain": "fake-provider",
                    "riskCaveat": "not investment advice; fake provider",
                }
            ]
        }
    if task == "stock":
        return {
            "summary": "fake-provider stock note",
            "whyNow": "fake-provider",
            "bullishFactors": ["fake-provider"],
            "riskFactors": ["fake-provider"],
        }
    if task == "snapshot":
        return {"narrative": "fake-provider narrative"}
    return {"note": "fake-provider", "echo": user[:80]}


def _fake_vector(text: str) -> list[float]:
    """Bag-of-words hashing into 32 dimensions, L2-normalized. Test double only."""
    import math
    import re

    buckets = [0.0] * 32
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    if not tokens:
        tokens = ["empty"]
    for token in tokens:
        buckets[hash(token) % 32] += 1.0
    norm = math.sqrt(sum(value * value for value in buckets)) or 1.0
    return [value / norm for value in buckets]
