from __future__ import annotations

import pytest
from pydantic import ValidationError

from config import Settings


class TestSettings:
    """Tests for Settings / configuration loading."""

    def test_valid_settings(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-validkeyvalue123")
        s = Settings()
        assert s.openrouter_api_key == "sk-or-validkeyvalue123"

    def test_missing_key_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
        with pytest.raises(ValidationError):
            Settings()

    def test_placeholder_key_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-xxxxxxxxxxxx")
        with pytest.raises(ValidationError, match="placeholder"):
            Settings()

    def test_too_short_key_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("OPENROUTER_API_KEY", "short")
        with pytest.raises(ValidationError):
            Settings()

    def test_default_port(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-validkeyvalue123")
        s = Settings()
        assert s.port == 3000

    def test_custom_port(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-validkeyvalue123")
        monkeypatch.setenv("PORT", "8080")
        s = Settings()
        assert s.port == 8080

    def test_port_out_of_range_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-validkeyvalue123")
        monkeypatch.setenv("PORT", "80")
        with pytest.raises(ValidationError):
            Settings()

    def test_default_models(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-validkeyvalue123")
        s = Settings()
        assert "perplexity" in s.keyword_research_model
        assert "claude" in s.profile_analysis_model
