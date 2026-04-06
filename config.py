from __future__ import annotations

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Attributes:
        openrouter_api_key: API key for OpenRouter (required).
        keyword_research_model: Model to use for keyword research.
        profile_analysis_model: Model to use for profile analysis.
        port: Port for the dashboard server (1024-65535).
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    openrouter_api_key: str = Field(..., min_length=10)
    keyword_research_model: str = Field(default="perplexity/sonar-pro")
    profile_analysis_model: str = Field(default="anthropic/claude-opus-4-5")
    port: int = Field(default=3000, ge=1024, le=65535)

    @field_validator("openrouter_api_key")
    @classmethod
    def _key_not_placeholder(cls, v: str) -> str:
        """Ensure API key is not the placeholder value."""
        if v.startswith("sk-or-xxx"):
            raise ValueError("Replace the placeholder OPENROUTER_API_KEY with your real key.")
        return v


def get_settings() -> Settings:
    """Load and validate settings from environment.

    Returns:
        Validated Settings instance.

    Raises:
        SystemExit: On missing or invalid configuration, after printing a clear error.
    """
    import sys

    import click

    try:
        return Settings()
    except Exception as exc:
        message = str(exc)
        # Sanitize: never expose the raw key in error messages
        if "openrouter_api_key" in message.lower() or "OPENROUTER_API_KEY" in message:
            click.echo(
                "Configuration error: OPENROUTER_API_KEY not set or invalid. "
                "Copy .env.example to .env and add your key.",
                err=True,
            )
        else:
            click.echo(f"Configuration error: {message}", err=True)
        sys.exit(1)
