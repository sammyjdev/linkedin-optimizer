from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from models.questionnaire import Context, Profile


class ChangeMade(BaseModel):
    """A single completed change from the dashboard checklist.

    Attributes:
        action_id: ID of the action that was completed (pattern: action_N).
        section_id: Section the action belongs to.
        original_text: The original profile text before the change.
        new_text: The updated profile text after the change.
        completed: Whether the action was marked complete.
    """

    action_id: str = Field(..., pattern=r"^action_\d+$")
    section_id: str = Field(..., min_length=1)
    original_text: str = Field(default="")
    new_text: str = Field(default="")
    completed: bool


class ReAnalysisInput(BaseModel):
    """Input for re-analysis after making profile changes.

    Attributes:
        type: Discriminator, always "re-analysis".
        previous_score: The score from the prior analysis.
        changes_made: List of changes applied since last analysis.
        updated_profile: The updated profile content.
        original_analysis: Raw original analysis data for context.
        context: The candidate's career context.
    """

    type: Literal["re-analysis"]
    previous_score: int = Field(..., ge=0, le=100)
    changes_made: list[ChangeMade] = Field(default_factory=list)
    updated_profile: Profile
    original_analysis: dict[str, Any] = Field(default_factory=dict)
    context: Context
