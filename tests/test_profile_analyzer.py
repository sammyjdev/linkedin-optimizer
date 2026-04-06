from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from models.analysis import AnalysisResult


class TestProfileAnalyzer:
    """Tests for ProfileAnalyzer agent."""

    def _make_client(self, response_text: str) -> MagicMock:
        client = MagicMock()
        client.chat = AsyncMock(return_value=response_text)
        return client

    def _make_questionnaire(self) -> object:
        from models.questionnaire import (
            Context,
            Experience,
            Profile,
            QuestionnaireInput,
        )

        return QuestionnaireInput(
            context=Context(
                focus="Full Stack",
                target_role="Senior Software Engineer",
                seniority="Senior",
                primary_stack="Python, React",
                location="Remote",
            ),
            profile=Profile(headline="Python Developer | React | Full Stack"),
            experiences=[
                Experience(
                    company="Acme Corp",
                    title="Full Stack Developer",
                    duration="2022-Present",
                    description="Built REST APIs with FastAPI.",
                )
            ],
        )

    def _make_keywords(self) -> object:
        from models.keywords import CompetitorAnalysis, KeywordResearchOutput, MarketKeywords

        return KeywordResearchOutput(
            focus="Full Stack",
            target_role="Senior Software Engineer",
            market_keywords=MarketKeywords(
                high_demand=["Python", "React", "Docker", "AWS", "Kubernetes"],
                title_variations=["Senior Software Engineer"],
                boolean_searches_common=['"Python" AND "Senior"', '"React" AND "Docker"', '"Full Stack"'],
            ),
            competitor_analysis=CompetitorAnalysis(avg_skills_count=25),
        )

    @pytest.mark.asyncio
    async def test_returns_valid_analysis(self, sample_analysis_data: dict) -> None:
        from agents.profile_analyzer import ProfileAnalyzer

        client = self._make_client(json.dumps(sample_analysis_data))
        analyzer = ProfileAnalyzer(client=client, model="anthropic/claude-opus-4-5")
        result = await analyzer.analyze(
            questionnaire=self._make_questionnaire(),
            keywords=self._make_keywords(),
        )
        assert isinstance(result, AnalysisResult)
        assert result.scores.current_total == 62
        assert len(result.top3_actions) == 3

    @pytest.mark.asyncio
    async def test_metadata_injected_if_missing(self, sample_analysis_data: dict) -> None:
        from agents.profile_analyzer import ProfileAnalyzer

        data = dict(sample_analysis_data)
        del data["metadata"]
        client = self._make_client(json.dumps(data))
        analyzer = ProfileAnalyzer(client=client, model="anthropic/claude-opus-4-5")
        result = await analyzer.analyze(
            questionnaire=self._make_questionnaire(),
            keywords=self._make_keywords(),
        )
        assert result.metadata.model == "anthropic/claude-opus-4-5"
        assert result.metadata.provider == "openrouter"

    @pytest.mark.asyncio
    async def test_invalid_json_raises(self) -> None:
        from agents.profile_analyzer import ProfileAnalyzer
        from clients.openrouter import InvalidResponseError

        client = self._make_client("not json")
        analyzer = ProfileAnalyzer(client=client, model="anthropic/claude-opus-4-5")
        with pytest.raises(InvalidResponseError):
            await analyzer.analyze(
                questionnaire=self._make_questionnaire(),
                keywords=self._make_keywords(),
            )

    @pytest.mark.asyncio
    async def test_top3_constraint_enforced(self, sample_analysis_data: dict) -> None:
        """AnalysisResult must raise if top3_actions has != 3 items."""
        from pydantic import ValidationError

        data = dict(sample_analysis_data)
        data["top3_actions"] = data["top3_actions"][:1]  # Only 1
        client = self._make_client(json.dumps(data))
        from agents.profile_analyzer import ProfileAnalyzer

        analyzer = ProfileAnalyzer(client=client, model="anthropic/claude-opus-4-5")
        with pytest.raises((ValidationError, Exception)):
            await analyzer.analyze(
                questionnaire=self._make_questionnaire(),
                keywords=self._make_keywords(),
            )


class TestAnalysisResultModel:
    """Pydantic model boundary tests for AnalysisResult."""

    def test_projected_less_than_current_raises(self, sample_analysis_data: dict) -> None:
        from pydantic import ValidationError

        data = dict(sample_analysis_data)
        data["scores"] = {
            "current_total": 80,
            "projected_total": 60,  # less than current — invalid
            "breakdown": {},
        }
        with pytest.raises(ValidationError, match="projected_total"):
            AnalysisResult.model_validate(data)

    def test_valid_analysis_parses(self, sample_analysis_data: dict) -> None:
        result = AnalysisResult.model_validate(sample_analysis_data)
        assert result.scores.current_total == 62
        assert result.scores.projected_total >= result.scores.current_total
