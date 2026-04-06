from __future__ import annotations

from clients.openrouter import OpenRouterClient
from models.keywords import KeywordResearchOutput
from prompts.keyword_research import build_keyword_research_prompt


class KeywordResearcher:
    """Agent that calls Perplexity via OpenRouter to research market keywords.

    Attributes:
        client: Shared OpenRouter HTTP client.
        model: OpenRouter model identifier for keyword research.
    """

    def __init__(self, client: OpenRouterClient, model: str) -> None:
        """Initialise the researcher.

        Args:
            client: Shared OpenRouter async client.
            model: Model to use (e.g. "perplexity/sonar-pro").
        """
        self._client = client
        self._model = model

    async def research(
        self,
        focus: str,
        target_role: str,
        primary_stack: str,
        reference_jds: list[str] | None = None,
    ) -> KeywordResearchOutput:
        """Run keyword research for the given role and context.

        Args:
            focus: Technical focus area.
            target_role: Desired job title.
            primary_stack: Main technologies used.
            reference_jds: Optional list of reference job descriptions.

        Returns:
            Validated KeywordResearchOutput.

        Raises:
            OpenRouterError: On API or network errors.
            InvalidResponseError: If the LLM response cannot be parsed.
            pydantic.ValidationError: If the parsed data doesn't match the schema.
        """
        import click

        from clients.openrouter import InvalidResponseError

        if reference_jds:
            for i, jd in enumerate(reference_jds):
                if len(jd) > 5000:
                    click.echo(
                        f"Warning: JD #{i + 1} truncated from {len(jd)} to 5000 chars.",
                        err=True,
                    )
                    reference_jds[i] = jd[:5000]

        prompt = build_keyword_research_prompt(
            focus=focus,
            target_role=target_role,
            primary_stack=primary_stack,
            reference_jds=reference_jds,
        )

        messages = [
            {
                "role": "user",
                "content": prompt,
            }
        ]

        # Perplexity does not support response_format; rely on the prompt
        raw = await self._client.chat(
            model=self._model,
            messages=messages,
            budget_key="keyword_research",
        )

        data = OpenRouterClient.extract_json(raw)
        return KeywordResearchOutput.model_validate(data)
