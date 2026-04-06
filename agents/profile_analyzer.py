from __future__ import annotations

from datetime import datetime, timezone

from clients.openrouter import InvalidResponseError, OpenRouterClient
from models.analysis import AnalysisResult
from models.keywords import KeywordResearchOutput
from models.questionnaire import QuestionnaireInput
from prompts.profile_analysis import build_profile_analysis_messages


class ProfileAnalyzer:
    """Agent that calls Claude via OpenRouter to analyze a LinkedIn profile.

    Attributes:
        client: Shared OpenRouter HTTP client.
        model: OpenRouter model identifier for profile analysis.
    """

    _ANALYSIS_TIMEOUT = 180.0  # Claude Opus can take longer for large prompts

    def __init__(self, client: OpenRouterClient, model: str) -> None:
        """Initialise the analyzer.

        Args:
            client: Shared OpenRouter async client.
            model: Model to use (e.g. "anthropic/claude-opus-4-5").
        """
        self._client = client
        self._model = model

    async def analyze(
        self,
        questionnaire: QuestionnaireInput,
        keywords: KeywordResearchOutput,
        reanalysis_context: object | None = None,
    ) -> AnalysisResult:
        """Run profile analysis and return a validated AnalysisResult.

        Args:
            questionnaire: Parsed and validated questionnaire input.
            keywords: Keyword research output from KeywordResearcher.
            reanalysis_context: Optional ReAnalysisInput for comparative analysis.

        Returns:
            Validated AnalysisResult.

        Raises:
            OpenRouterError: On API or network errors.
            InvalidResponseError: If the LLM response cannot be parsed.
            pydantic.ValidationError: If the parsed data doesn't match the schema.
        """
        from pydantic import ValidationError

        messages = build_profile_analysis_messages(
            questionnaire=questionnaire,
            keywords=keywords,
            reanalysis_context=reanalysis_context,
        )

        raw = await self._client.chat(
            model=self._model,
            messages=messages,
            budget_key="reanalysis" if reanalysis_context else "profile_analysis",
            # Claude via OpenRouter supports json_object response_format
            response_format={"type": "json_object"},
            timeout=self._ANALYSIS_TIMEOUT,
        )

        data = OpenRouterClient.extract_json(raw)

        # Inject metadata if missing or incomplete (LLM sometimes omits it)
        if "metadata" not in data or not isinstance(data.get("metadata"), dict):
            data["metadata"] = {}
        meta = data["metadata"]
        if not meta.get("analyzed_at"):
            meta["analyzed_at"] = datetime.now(timezone.utc).isoformat()
        if not meta.get("model"):
            meta["model"] = self._model
        if reanalysis_context is not None:
            meta["input_type"] = "reanalysis"
        else:
            meta.setdefault("input_type", "initial")
        meta["provider"] = "openrouter"

        try:
            result = AnalysisResult.model_validate(data)
        except ValidationError as exc:
            raise ValidationError(exc.errors()) from exc

        if not result.sections:
            raise InvalidResponseError(
                "Analysis returned no sections. The LLM response may be malformed."
            )

        return result
