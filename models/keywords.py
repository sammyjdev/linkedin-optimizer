from __future__ import annotations

from pydantic import BaseModel, Field


class MarketKeywords(BaseModel):
    """Keywords and search terms used by recruiters in the market.

    Attributes:
        high_demand: Top hard skills most demanded.
        title_variations: Job title variations recruiters search for.
        certifications: Valued certifications in the market.
        boolean_searches_common: Common boolean search strings recruiters use.
        trending: Emerging/trending keywords in the market.
    """

    high_demand: list[str] = Field(..., min_length=5, max_length=30)
    title_variations: list[str] = Field(..., min_length=1, max_length=20)
    certifications: list[str] = Field(default_factory=list)
    boolean_searches_common: list[str] = Field(..., min_length=3, max_length=10)
    trending: list[str] = Field(default_factory=list)


class CompetitorAnalysis(BaseModel):
    """Aggregated stats from competing profiles.

    Attributes:
        avg_skills_count: Average number of skills on similar profiles.
        avg_about_length: Average character count of About sections.
        top_certifications: Most common certifications on competitor profiles.
    """

    avg_skills_count: int = Field(..., ge=0, le=100)
    avg_about_length: int = Field(default=0, ge=0)
    top_certifications: list[str] = Field(default_factory=list)


class KeywordResearchOutput(BaseModel):
    """Full output from the keyword research agent.

    Attributes:
        focus: The technical focus area researched.
        target_role: The target role researched.
        market_keywords: Keywords and search data for the role.
        competitor_analysis: Aggregated competitor profile stats.
    """

    focus: str
    target_role: str
    market_keywords: MarketKeywords
    competitor_analysis: CompetitorAnalysis
