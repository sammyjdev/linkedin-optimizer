from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Context(BaseModel):
    """Context about the candidate's career goals.

    Attributes:
        focus: Primary technical focus area (e.g. "Full Stack", "Backend").
        target_role: Desired job title.
        seniority: Target seniority level.
        primary_stack: Main technologies used.
        location: Candidate's location (city/country or "Remote").
        open_to_remote: Whether the candidate is open to remote work.
        activity_frequency: How often they post/engage on LinkedIn.
    """

    focus: str = Field(..., min_length=2, max_length=100)
    target_role: str = Field(..., min_length=2, max_length=150)
    seniority: str = Field(..., min_length=2, max_length=50)
    primary_stack: str = Field(..., min_length=2, max_length=300)
    location: str = Field(..., min_length=2, max_length=150)
    open_to_remote: bool = Field(default=True)
    activity_frequency: str = Field(default="")


class Experience(BaseModel):
    """A single work experience entry.

    Attributes:
        company: Company name.
        title: Job title held.
        duration: Duration (e.g. "Jan 2022 – Present").
        description: Role description and achievements.
    """

    company: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    duration: str = Field(default="")
    description: str = Field(default="")


class Certification(BaseModel):
    """A professional certification.

    Attributes:
        name: Certification name.
        issuer: Issuing organization.
        year: Year obtained.
        expired: Whether the certification has expired.
    """

    name: str = Field(..., min_length=1)
    issuer: str = Field(default="")
    year: str = Field(default="")
    expired: bool = Field(default=False)


class Recommendation(BaseModel):
    """A LinkedIn recommendation.

    Attributes:
        author: Name of the recommender.
        relationship: How they know the candidate.
        summary: Brief summary of the recommendation content.
    """

    author: str = Field(..., min_length=1)
    relationship: str = Field(default="")
    summary: str = Field(default="")


class Profile(BaseModel):
    """The candidate's current LinkedIn profile content.

    Attributes:
        headline: Current profile headline (max 220 chars).
        about: About section text.
        skills: List of skills listed on the profile.
        location_shown: Location displayed on the profile.
        photo: Whether a profile photo is present.
        banner: Whether a custom banner is present.
        featured: List of featured items/links.
        has_open_to_work: Whether Open To Work banner is enabled.
        has_blue_check: Whether the profile has a Premium badge.
    """

    headline: str = Field(..., min_length=5, max_length=220)
    about: str = Field(default="")
    skills: list[str] = Field(default_factory=list, max_length=50)
    location_shown: str = Field(default="")
    photo: bool = Field(default=False)
    banner: bool = Field(default=False)
    featured: list[str] = Field(default_factory=list)
    has_open_to_work: bool = Field(default=False)
    has_blue_check: bool = Field(default=False)


class QuestionnaireInput(BaseModel):
    """Full parsed questionnaire input.

    Attributes:
        context: Career goals and context.
        profile: Current LinkedIn profile content.
        experiences: Work history entries.
        skills: Skills list (can be separate from profile.skills).
        certifications: Professional certifications.
        recommendations: LinkedIn recommendations received.
        reference_jds: Optional job descriptions for keyword context (max 5).
    """

    context: Context
    profile: Profile
    experiences: list[Experience] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list, max_length=50)
    certifications: list[Certification] = Field(default_factory=list)
    recommendations: list[Recommendation] = Field(default_factory=list)
    reference_jds: list[str] = Field(default_factory=list, max_length=5)
