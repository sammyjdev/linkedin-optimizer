from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Metadata(BaseModel):
    """Analysis metadata.

    Attributes:
        analyzed_at: ISO 8601 timestamp of the analysis.
        model: Model used for the analysis.
        input_type: Whether this was an initial analysis or re-analysis.
        provider: Always "openrouter".
    """

    analyzed_at: str
    model: str
    input_type: Literal["initial", "reanalysis"] = "initial"
    provider: Literal["openrouter"] = "openrouter"


class ScoreBreakdownItem(BaseModel):
    """Score for a single profile section.

    Attributes:
        score: Points allocated to this section.
        max_score: Maximum possible points for this section.
        label: Human-readable section label.
    """

    score: int = Field(..., ge=0)
    max_score: int = Field(..., ge=0)
    label: str = Field(default="")


class Scores(BaseModel):
    """Overall and projected scores.

    Attributes:
        current_total: Current total score (0-100).
        projected_total: Projected score after applying all actions.
        breakdown: Per-section score breakdown.
    """

    current_total: int = Field(..., ge=0, le=100)
    projected_total: int = Field(..., ge=0, le=100)
    breakdown: dict[str, ScoreBreakdownItem] = Field(default_factory=dict)

    @model_validator(mode="after")
    def projected_gte_current(self) -> Scores:
        """Ensure projected score is not less than current score."""
        if self.projected_total < self.current_total:
            raise ValueError(
                f"projected_total ({self.projected_total}) must be >= "
                f"current_total ({self.current_total})"
            )
        return self


class Action(BaseModel):
    """A single recommended optimization action.

    Attributes:
        id: Unique identifier (pattern: action_N).
        title: Short action title.
        description: Detailed description of what to change.
        exact_text: Suggested exact text to use (if applicable).
        priority: Priority level.
        estimated_time: Human-readable time estimate.
        points_gain: Estimated score improvement.
        impact: Why this action matters algorithmically.
    """

    id: str = Field(..., pattern=r"^action_\d+$")
    title: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    exact_text: str = Field(default="")
    priority: Literal["HIGH", "MEDIUM", "LOW"] = "MEDIUM"
    estimated_time: str = Field(default="")
    points_gain: int = Field(default=0, ge=0)
    impact: str = Field(..., min_length=1)


class Section(BaseModel):
    """Analysis for a single LinkedIn profile section.

    Attributes:
        id: Section identifier (e.g. "headline", "about").
        title: Human-readable section title.
        strengths: List of what is already well-optimized.
        weaknesses: List of what is underperforming.
        actions: Recommended actions to improve this section.
        algorithmic_reason: How LinkedIn's algorithm treats this section.
    """

    id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    actions: list[Action] = Field(default_factory=list)
    algorithmic_reason: str = Field(default="")


class BooleanSimulationItem(BaseModel):
    """Result of a simulated recruiter boolean search.

    Attributes:
        query: The boolean search query.
        found: Whether the profile would be returned by this query.
        reason: Explanation for the result.
    """

    query: str = Field(..., min_length=1)
    found: bool
    reason: str = Field(default="")


class Top3Action(BaseModel):
    """One of the top 3 highest-priority actions across all sections.

    Attributes:
        rank: Rank (1, 2, or 3).
        action_id: Reference to the action ID.
        section_id: Section this action belongs to.
        impact: Why this is a priority action.
    """

    rank: int = Field(..., ge=1, le=3)
    action_id: str = Field(..., pattern=r"^action_\d+$")
    section_id: str = Field(..., min_length=1)
    impact: str = Field(..., min_length=1)


class ProfileMarketKeywords(BaseModel):
    """Keyword gap analysis comparing profile against market keywords.

    Attributes:
        present_in_profile: High-value keywords already in the profile.
        missing_high_value: High-demand keywords missing from the profile.
        recommended_additions: Additional keywords worth adding.
    """

    present_in_profile: list[str] = Field(default_factory=list)
    missing_high_value: list[str] = Field(default_factory=list)
    recommended_additions: list[str] = Field(default_factory=list)


class AnalysisResult(BaseModel):
    """Full analysis result output.

    Attributes:
        metadata: Analysis metadata.
        scores: Current and projected scores.
        sections: Per-section analysis with actions.
        top3_actions: Top 3 priority actions across all sections.
        boolean_simulation: Simulated boolean search results.
        market_keywords: Keyword gap analysis.
    """

    metadata: Metadata
    scores: Scores
    sections: list[Section] = Field(..., min_length=1)
    top3_actions: list[Top3Action] = Field(..., min_length=3, max_length=3)
    boolean_simulation: list[BooleanSimulationItem] = Field(default_factory=list)
    market_keywords: ProfileMarketKeywords

    @model_validator(mode="after")
    def top3_has_exactly_3(self) -> AnalysisResult:
        """Ensure exactly 3 top priority actions are present."""
        if len(self.top3_actions) != 3:
            raise ValueError(
                f"Analysis must include exactly 3 top priority actions, "
                f"got {len(self.top3_actions)}"
            )
        return self
