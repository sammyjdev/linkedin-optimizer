from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from models.keywords import KeywordResearchOutput


class TestKeywordResearcher:
    """Tests for KeywordResearcher agent."""

    def _make_client(self, response_json: dict) -> MagicMock:
        client = MagicMock()
        client.chat = AsyncMock(return_value=json.dumps(response_json))
        return client

    def _valid_response(self) -> dict:
        return {
            "focus": "Full Stack",
            "target_role": "Senior Software Engineer",
            "market_keywords": {
                "high_demand": ["Python", "React", "Docker", "AWS", "Kubernetes"],
                "title_variations": ["Senior Software Engineer", "Full Stack Developer"],
                "certifications": ["AWS Certified"],
                "boolean_searches_common": [
                    '"Python" AND "Senior"',
                    '"React" AND "Docker"',
                    '"Full Stack" AND "AWS"',
                ],
                "trending": ["GenAI", "LLM"],
            },
            "competitor_analysis": {
                "avg_skills_count": 25,
                "avg_about_length": 1200,
                "top_certifications": ["AWS"],
            },
        }

    @pytest.mark.asyncio
    async def test_returns_valid_output(self) -> None:
        from agents.keyword_researcher import KeywordResearcher

        client = self._make_client(self._valid_response())
        researcher = KeywordResearcher(client=client, model="perplexity/sonar-pro")
        result = await researcher.research(
            focus="Full Stack",
            target_role="Senior Software Engineer",
            primary_stack="Python, React",
        )
        assert isinstance(result, KeywordResearchOutput)
        assert result.focus == "Full Stack"
        assert len(result.market_keywords.high_demand) >= 5

    @pytest.mark.asyncio
    async def test_jd_truncated(self, capsys: pytest.CaptureFixture) -> None:
        from agents.keyword_researcher import KeywordResearcher

        client = self._make_client(self._valid_response())
        researcher = KeywordResearcher(client=client, model="perplexity/sonar-pro")
        long_jd = "x" * 6000
        result = await researcher.research(
            focus="Backend",
            target_role="Engineer",
            primary_stack="Python",
            reference_jds=[long_jd],
        )
        assert isinstance(result, KeywordResearchOutput)
        # Warning should have been emitted to stderr
        captured = capsys.readouterr()
        assert "truncated" in captured.err.lower()

    @pytest.mark.asyncio
    async def test_invalid_llm_response_raises(self) -> None:
        from agents.keyword_researcher import KeywordResearcher
        from clients.openrouter import InvalidResponseError

        client = MagicMock()
        client.chat = AsyncMock(return_value="not json at all")
        researcher = KeywordResearcher(client=client, model="perplexity/sonar-pro")
        with pytest.raises(InvalidResponseError):
            await researcher.research(focus="X", target_role="Y", primary_stack="Z")
