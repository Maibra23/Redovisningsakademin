"""Hugging Face Inference Providers client (methodology section 3.10).

Adapted from utils/llm.py in the owner's ekonomistyrning repository, with the
same models and providers: the token from the environment or Streamlit secrets,
Qwen3-14B at DeepInfra, then at NextBit, with Qwen3-Next-80B-A3B-Instruct as the
last fallback, Qwen3's thinking switched off and any thinking block removed, a
timeout, and a cache so
an identical prompt is sent only once per process. Every failure is logged and
raised as ModelUnavailable, so callers handle one error type.
"""

import hashlib
import logging
import os
import re
import threading
from collections import OrderedDict
from dataclasses import dataclass

import streamlit as st

logger = logging.getLogger(__name__)

TOKEN_KEY = "HF_TOKEN"
# The same models and providers as ekonomistyrning and Juridikverkstan, with
# the provider Wraith uses first. All fixed: LLM_MODEL and LLM_PROVIDER are not
# read, so no secret can move the app to a model no provider serves.
DEFAULT_MODEL = "Qwen/Qwen3-14B"
DEFAULT_PROVIDER = "deepinfra"
# The same model at a second provider, tried before the fallback model.
BACKUP_PROVIDER = "nextbit"
# Much more expensive, so tried only when Qwen3-14B fails at both providers for
# any reason but the token or the account.
FALLBACK_MODEL = "Qwen/Qwen3-Next-80B-A3B-Instruct"
# Every call walks these "model:provider" routes in order.
ROUTES = (
    f"{DEFAULT_MODEL}:{DEFAULT_PROVIDER}",
    f"{DEFAULT_MODEL}:{BACKUP_PROVIDER}",
    f"{FALLBACK_MODEL}:{DEFAULT_PROVIDER}",
)
# The router's OpenAI compatible endpoint takes "model:provider". huggingface_hub
# has no deepinfra client: provider="deepinfra" is refused, and "auto" resolves
# Qwen3-14B to deepinfra and then fails the same way on the 0.x versions.
ROUTER_URL = "https://router.huggingface.co/v1"
# Unauthorized, payment required, forbidden: another model would fail the same way.
NO_FALLBACK_STATUS = frozenset({401, 402, 403})
TIMEOUT_SECONDS = 30
DEFAULT_MAX_TOKENS = 500
TEMPERATURE = 0.2
CACHE_SIZE = 256
NO_THINK = "/no_think"

# Qwen3 writes its reasoning in <think> blocks before the answer.
THINK_BLOCK = re.compile(r"<think>.*?</think>\s*", flags=re.DOTALL)


class ModelUnavailable(RuntimeError):
    """The model cannot answer: no token, no library, network error or a refused call."""


def setting(key: str) -> str | None:
    """A setting from the environment, then Streamlit secrets (as storage/db.py)."""
    value = os.environ.get(key)
    if value:
        return value
    try:
        value = st.secrets.get(key)
    except FileNotFoundError:
        return None
    return str(value) if value else None


@dataclass(frozen=True)
class ModelConfig:
    token: str | None
    model: str
    provider: str


def load_config() -> ModelConfig:
    return ModelConfig(token=setting(TOKEN_KEY), model=DEFAULT_MODEL, provider=DEFAULT_PROVIDER)


def is_configured() -> bool:
    """True when a token is set. Does not call the model."""
    return load_config().token is not None


def strip_thinking(text: str) -> str:
    """Remove thinking blocks; an unclosed one (the token limit was hit) removes the rest."""
    cleaned = THINK_BLOCK.sub("", text)
    return cleaned.split("<think>", 1)[0].strip()


def _with_no_think(user_prompt: str, model: str) -> str:
    """Switch off Qwen3's reasoning so the whole token budget goes to the answer.

    Instruct models such as the fallback never think and get the prompt unchanged.
    """
    name = model.lower()
    if "qwen3" not in name or "instruct" in name or NO_THINK in user_prompt:
        return user_prompt
    return f"{user_prompt}\n{NO_THINK}"


def routed_model(model: str, provider: str = DEFAULT_PROVIDER) -> str:
    """The model id for the router, "Qwen/Qwen3-14B:deepinfra"; an id with a provider is kept."""
    if ":" in model or not provider or provider == "auto":
        return model
    return f"{model}:{provider}"


def routes(config: ModelConfig) -> list[str]:
    """The "model:provider" routes to try, in order: the configured one first."""
    first = routed_model(config.model, config.provider)
    return [first] + [route for route in ROUTES if route != first]


def status_code(error: BaseException) -> int | None:
    """The HTTP status of a failed call, if the error carries a response."""
    status = getattr(getattr(error, "response", None), "status_code", None)
    return status if isinstance(status, int) else None


def prompt_key(config: ModelConfig, system_prompt: str, user_prompt: str,
               max_tokens: int, temperature: float = TEMPERATURE) -> str:
    """Cache key: the model and everything sent to it."""
    payload = "\n||\n".join((config.model, config.provider, str(max_tokens), str(temperature),
                             system_prompt, user_prompt))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


_cache: OrderedDict[str, str] = OrderedDict()
_cache_lock = threading.Lock()


def cached(key: str) -> str | None:
    """The stored answer for an identical earlier prompt, if any."""
    with _cache_lock:
        if key not in _cache:
            return None
        _cache.move_to_end(key)
        return _cache[key]


def remember(key: str, answer: str) -> None:
    with _cache_lock:
        _cache[key] = answer
        _cache.move_to_end(key)
        while len(_cache) > CACHE_SIZE:
            _cache.popitem(last=False)


def chat(config: ModelConfig, system_prompt: str, user_prompt: str,
         max_tokens: int = DEFAULT_MAX_TOKENS, temperature: float = TEMPERATURE) -> str:
    """One chat completion; the answer without thinking blocks."""
    if not config.token:
        raise ModelUnavailable("no token")
    try:
        from huggingface_hub import InferenceClient
    except ImportError as error:
        raise ModelUnavailable("huggingface_hub is not installed") from error
    client = InferenceClient(base_url=ROUTER_URL, api_key=config.token, timeout=TIMEOUT_SECONDS)
    last: Exception | None = None
    for route in routes(config):
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": _with_no_think(user_prompt, route)},
        ]
        try:
            response = client.chat_completion(messages=messages, model=route,
                                              max_tokens=max_tokens, temperature=temperature)
            return strip_thinking(response.choices[0].message.content or "")
        except Exception as error:  # every library or network failure means the model is off
            last = error
            logger.warning("model call to %s failed: %s", route, error)
            if status_code(error) in NO_FALLBACK_STATUS:
                break
    raise ModelUnavailable(f"{type(last).__name__}: {last}") from last
