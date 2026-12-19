from unittest.mock import Mock
from types import SimpleNamespace

from core.providers import gemini


def test_gemini_missing_key_is_reported(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    text, error = gemini.generate("Synthetic prompt")
    assert text is None and "GEMINI_API_KEY" in error


def test_gemini_uses_configured_model_and_returns_text(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")
    fake_client = Mock()
    fake_client.models.generate_content.return_value = Mock(text="Grounded response.", candidates=[])
    monkeypatch.setattr(gemini.genai, "Client", Mock(return_value=fake_client))
    text, error = gemini.generate("Synthetic prompt")
    assert text == "Grounded response." and error is None
    assert fake_client.models.generate_content.call_args.kwargs["model"] == "test-model"


def test_gemini_empty_response_is_handled(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")
    fake_client = Mock()
    fake_client.models.generate_content.return_value = Mock(text="  ", candidates=[])
    monkeypatch.setattr(gemini.genai, "Client", Mock(return_value=fake_client))
    text, error = gemini.generate("Synthetic prompt")
    assert text is None and "empty" in error


def test_gemini_404_uses_account_listed_verified_model(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "unavailable-model")
    fake_client = Mock()
    missing = RuntimeError("not found")
    missing.code = 404
    fake_client.models.generate_content.side_effect = [missing, Mock(text="READY", candidates=[])]
    fake_client.models.list.return_value = [
        SimpleNamespace(name="models/gemma-4-26b-a4b-it", supported_actions=["generateContent"]),
        SimpleNamespace(name="models/gemini-helium", supported_actions=["generateContent"]),
    ]
    monkeypatch.setattr(gemini.genai, "Client", Mock(return_value=fake_client))
    text, error = gemini.generate("Synthetic prompt")
    assert text == "READY" and error is None
    assert fake_client.models.generate_content.call_args.kwargs["model"] == "gemini-helium"


def test_gemini_retries_transient_server_failure_once(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")
    monkeypatch.setattr(gemini.time, "sleep", lambda _seconds: None)
    fake_client = Mock()
    transient = RuntimeError("temporary service failure")
    transient.code = 503
    fake_client.models.generate_content.side_effect = [transient, Mock(text="READY", candidates=[])]
    monkeypatch.setattr(gemini.genai, "Client", Mock(return_value=fake_client))
    text, error = gemini.generate("Synthetic prompt")
    assert text == "READY" and error is None
    assert fake_client.models.generate_content.call_count == 2
