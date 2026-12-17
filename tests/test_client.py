"""The model client: models, provider routing and the fallback, without a network."""

import huggingface_hub
import pytest

from ra.llm import client


class _Reply:
    def __init__(self, text):
        message = type("Message", (), {"content": text})()
        self.choices = [type("Choice", (), {"message": message})()]


class _HttpError(Exception):
    def __init__(self, status):
        super().__init__(f"HTTP {status}")
        self.response = type("Response", (), {"status_code": status})()


@pytest.fixture
def router(monkeypatch):
    """A fake InferenceClient that records its settings and the routed model ids."""
    calls = {"init": None, "models": [], "user": [], "failures": {}}

    class FakeInferenceClient:
        def __init__(self, **kwargs):
            calls["init"] = kwargs

        def chat_completion(self, *, messages, model, **kwargs):
            calls["models"].append(model)
            calls["user"].append(messages[-1]["content"])
            if model in calls["failures"]:
                raise calls["failures"][model]
            return _Reply(f"svar från {model}")

    monkeypatch.setattr(huggingface_hub, "InferenceClient", FakeInferenceClient)
    return calls


CONFIG = client.ModelConfig(token="hf_x", model=client.DEFAULT_MODEL,
                            provider=client.DEFAULT_PROVIDER)
PRIMARY = "Qwen/Qwen3-14B:deepinfra"
BACKUP = "Qwen/Qwen3-14B:nextbit"
FALLBACK = "Qwen/Qwen3-Next-80B-A3B-Instruct:deepinfra"


def test_model_and_provider_are_fixed(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_x")
    monkeypatch.setenv("LLM_MODEL", "Qwen/Qwen3-8B")
    monkeypatch.setenv("LLM_PROVIDER", "featherless-ai")
    config = client.load_config()
    assert (config.model, config.provider) == ("Qwen/Qwen3-14B", "deepinfra")


def test_routed_model():
    assert client.routed_model(client.DEFAULT_MODEL) == PRIMARY
    assert client.routed_model(client.FALLBACK_MODEL) == FALLBACK
    assert client.routed_model("Qwen/Qwen3-14B:together") == "Qwen/Qwen3-14B:together"


def test_chat_goes_through_the_router_to_the_default_model(router):
    assert client.chat(CONFIG, "sys", "fråga") == f"svar från {PRIMARY}"
    assert router["init"]["base_url"] == client.ROUTER_URL
    assert router["models"] == [PRIMARY]
    assert router["user"][0].endswith("/no_think")


def test_routes_try_nextbit_before_the_fallback_model():
    assert client.ROUTES == (PRIMARY, BACKUP, FALLBACK)


def test_chat_tries_nextbit_when_deepinfra_fails(router):
    router["failures"][PRIMARY] = _HttpError(429)
    assert client.chat(CONFIG, "sys", "fråga") == f"svar från {BACKUP}"
    assert router["models"] == [PRIMARY, BACKUP]
    assert router["user"][1].endswith("/no_think")


def test_chat_falls_back_when_both_providers_fail(router):
    router["failures"].update({PRIMARY: _HttpError(400), BACKUP: _HttpError(503)})
    assert client.chat(CONFIG, "sys", "fråga") == f"svar från {FALLBACK}"
    assert router["models"] == [PRIMARY, BACKUP, FALLBACK]
    # The instruct fallback never thinks, so it gets no /no_think switch.
    assert router["user"][2] == "fråga"


@pytest.mark.parametrize("status", [401, 402, 403])
def test_chat_does_not_fall_back_on_a_token_error(router, status):
    router["failures"][PRIMARY] = _HttpError(status)
    with pytest.raises(client.ModelUnavailable):
        client.chat(CONFIG, "sys", "fråga")
    assert router["models"] == [PRIMARY]


def test_chat_raises_when_every_model_fails(router):
    router["failures"].update({PRIMARY: _HttpError(500), BACKUP: _HttpError(500),
                               FALLBACK: _HttpError(500)})
    with pytest.raises(client.ModelUnavailable):
        client.chat(CONFIG, "sys", "fråga")


def test_chat_without_token_is_unavailable():
    with pytest.raises(client.ModelUnavailable):
        client.chat(client.ModelConfig(token=None, model=client.DEFAULT_MODEL,
                                       provider=client.DEFAULT_PROVIDER), "sys", "fråga")
