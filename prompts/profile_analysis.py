from __future__ import annotations

import json

ANALYSIS_JSON_SCHEMA = """\
JSON SCHEMA — return EXACTLY this structure:

{
  "metadata": {
    "analyzed_at": "<ISO 8601 timestamp>",
    "model": "<model name>",
    "input_type": "initial",
    "provider": "openrouter"
  },
  "scores": {
    "current_total": <integer 0-100>,
    "projected_total": <integer 0-100, must be >= current_total>,
    "breakdown": {
      "<section_id>": {
        "score": <integer>,
        "max_score": <integer>,
        "label": "<human label>"
      }
    }
  },
  "sections": [
    {
      "id": "<section_id, e.g. headline>",
      "title": "<Section Title>",
      "strengths": ["what is well optimized..."],
      "weaknesses": ["what is underperforming..."],
      "actions": [
        {
          "id": "action_1",
          "title": "<short action title>",
          "description": "<detailed description>",
          "exact_text": "<suggested exact text to use, or empty string>",
          "priority": "HIGH|MEDIUM|LOW",
          "estimated_time": "e.g. 5 min",
          "points_gain": <integer>,
          "impact": "<why this matters algorithmically>"
        }
      ],
      "algorithmic_reason": "<how LinkedIn algorithm treats this section>"
    }
  ],
  "top3_actions": [
    {
      "rank": 1,
      "action_id": "action_<N>",
      "section_id": "<section_id>",
      "impact": "<why this is the top priority>"
    },
    {
      "rank": 2,
      "action_id": "action_<N>",
      "section_id": "<section_id>",
      "impact": "<why this is second priority>"
    },
    {
      "rank": 3,
      "action_id": "action_<N>",
      "section_id": "<section_id>",
      "impact": "<why this is third priority>"
    }
  ],
  "boolean_simulation": [
    {
      "query": "<boolean search string>",
      "found": true,
      "reason": "<why found or not found>"
    }
  ],
  "market_keywords": {
    "present_in_profile": ["keyword1", "keyword2"],
    "missing_high_value": ["missing_keyword1"],
    "recommended_additions": ["keyword_to_add"]
  }
}
"""


PROFILE_ANALYSIS_USER_PROMPT = """\
Analyze the following LinkedIn profile and provide optimization recommendations.

## CANDIDATE CONTEXT
- Focus: {focus}
- Target Role: {target_role}
- Seniority: {seniority}
- Primary Stack: {primary_stack}
- Location: {location}
- Open to Remote: {open_to_remote}
- Activity Frequency: {activity_frequency}

## CURRENT PROFILE

### Headline
{headline}

### About
{about}

### Location on Profile
{location_shown}

### Profile completeness
- Photo: {photo}
- Banner: {banner}
- Open to Work: {has_open_to_work}
- Premium / Blue Check: {has_blue_check}
- Featured items: {featured}

### Skills
{skills}

### Experience
{experiences}

### Certifications
{certifications}

### Recommendations
{recommendations}

## MARKET KEYWORDS (from Perplexity research)
{market_keywords_json}

## COMPETITOR ANALYSIS
{competitor_analysis_json}

{reanalysis_section}

Analyze this profile and return your assessment as JSON following the schema in your system prompt.
Analyze sections: headline, about, skills, experience, location, engagement.
Ensure action IDs are globally unique (action_1, action_2, ...) across all sections.
"""


def build_profile_analysis_messages(
    questionnaire: object,
    keywords: object,
    reanalysis_context: object | None = None,
) -> list[dict[str, str]]:
    """Build the messages list for the profile analysis LLM call.

    Args:
        questionnaire: QuestionnaireInput instance.
        keywords: KeywordResearchOutput instance.
        reanalysis_context: Optional ReAnalysisInput for comparative analysis.

    Returns:
        List of message dicts with 'role' and 'content'.
    """
    from prompts.system_prompts import (
        PROFILE_ANALYSIS_SYSTEM_PROMPT,
        REANALYSIS_ADDENDUM,
    )

    # Build system prompt with schema
    from prompts.profile_analysis import ANALYSIS_JSON_SCHEMA

    system_content = PROFILE_ANALYSIS_SYSTEM_PROMPT.format(schema=ANALYSIS_JSON_SCHEMA)

    if reanalysis_context is not None:
        changes_lines = []
        for change in reanalysis_context.changes_made:
            if change.completed:
                changes_lines.append(
                    f"  - [{change.action_id}] Section: {change.section_id}\n"
                    f"    Before: {change.original_text!r}\n"
                    f"    After:  {change.new_text!r}"
                )
        changes_summary = "\n".join(changes_lines) if changes_lines else "  (no changes recorded)"
        reanalysis_section = REANALYSIS_ADDENDUM.format(
            previous_score=reanalysis_context.previous_score,
            changes_summary=changes_summary,
        )
    else:
        reanalysis_section = ""

    # Format experience
    experiences_text = ""
    for exp in questionnaire.experiences:
        experiences_text += (
            f"\n### {exp.title} at {exp.company} ({exp.duration})\n{exp.description}\n"
        )

    certifications_text = "\n".join(
        f"- {c.name} ({c.issuer}, {c.year})" + (" [EXPIRED]" if c.expired else "")
        for c in questionnaire.certifications
    ) or "None"

    recommendations_text = "\n".join(
        f"- From {r.author} ({r.relationship}): {r.summary}"
        for r in questionnaire.recommendations
    ) or "None"

    skills_text = ", ".join(questionnaire.skills) or "None"
    featured_text = ", ".join(questionnaire.profile.featured) or "None"

    user_content = PROFILE_ANALYSIS_USER_PROMPT.format(
        focus=questionnaire.context.focus,
        target_role=questionnaire.context.target_role,
        seniority=questionnaire.context.seniority,
        primary_stack=questionnaire.context.primary_stack,
        location=questionnaire.context.location,
        open_to_remote=questionnaire.context.open_to_remote,
        activity_frequency=questionnaire.context.activity_frequency,
        headline=questionnaire.profile.headline,
        about=questionnaire.profile.about or "(empty)",
        location_shown=questionnaire.profile.location_shown or "(not set)",
        photo="Yes" if questionnaire.profile.photo else "No",
        banner="Yes" if questionnaire.profile.banner else "No",
        has_open_to_work="Yes" if questionnaire.profile.has_open_to_work else "No",
        has_blue_check="Yes" if questionnaire.profile.has_blue_check else "No",
        featured=featured_text,
        skills=skills_text,
        experiences=experiences_text or "None",
        certifications=certifications_text,
        recommendations=recommendations_text,
        market_keywords_json=json.dumps(
            keywords.market_keywords.model_dump(), indent=2, ensure_ascii=False
        ),
        competitor_analysis_json=json.dumps(
            keywords.competitor_analysis.model_dump(), indent=2, ensure_ascii=False
        ),
        reanalysis_section=reanalysis_section,
    )

    return [
        {"role": "system", "content": system_content},
        {"role": "user", "content": user_content},
    ]
