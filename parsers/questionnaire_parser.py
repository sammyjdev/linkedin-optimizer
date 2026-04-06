from __future__ import annotations

import re
from pathlib import Path

import click

from models.questionnaire import (
    Certification,
    Context,
    Experience,
    Profile,
    QuestionnaireInput,
    Recommendation,
)

# Max chars per JD to avoid huge prompts
_MAX_JD_CHARS = 5000


def parse_questionnaire(file_path: str) -> QuestionnaireInput:
    """Parse a questionnaire file (.md or .json) into a QuestionnaireInput.

    Args:
        file_path: Path to the filled questionnaire file.

    Returns:
        Validated QuestionnaireInput.

    Raises:
        SystemExit: On missing required fields or parse errors.
    """
    import sys

    path = Path(file_path)
    suffix = path.suffix.lower()

    try:
        if suffix == ".json":
            return _parse_json(path)
        else:
            return _parse_markdown(path)
    except ValueError as exc:
        click.echo(f"Questionnaire parse error: {exc}", err=True)
        sys.exit(1)


def _parse_json(path: Path) -> QuestionnaireInput:
    """Parse a JSON questionnaire file."""
    raw = path.read_text(encoding="utf-8")
    return QuestionnaireInput.model_validate_json(raw)


def _parse_markdown(path: Path) -> QuestionnaireInput:
    """Parse a Markdown questionnaire file."""
    text = path.read_text(encoding="utf-8")

    def _get(label: str, default: str = "") -> str:
        """Extract value for a bold label from same line or next non-empty line."""
        lines = text.splitlines()
        label_re = re.compile(
            rf"\*\*{re.escape(label)}(?::)?\*\*\s*:?",
            re.IGNORECASE,
        )

        for i, line in enumerate(lines):
            if not label_re.search(line):
                continue

            # Case 1: value is on the same line after the last colon.
            if ":" in line:
                tail = line.split(":")[-1].strip()
                if tail:
                    return tail

            # Case 2: value is on a subsequent non-empty line.
            for j in range(i + 1, len(lines)):
                candidate = lines[j].strip()
                if not candidate:
                    continue
                if candidate.startswith("#"):
                    continue
                if candidate.startswith("**"):
                    # Hit the next field before finding a value.
                    break
                return candidate

        return default

    def _get_bool(label: str, default: bool = False) -> bool:
        val = _get(label, "yes" if default else "no").lower()
        return val in ("yes", "true", "1", "y")

    def _get_section(heading: str) -> str:
        """Extract text under a ## heading until the next ## heading."""
        pattern = rf"## {re.escape(heading)}\s*\n(.*?)(?=\n## |\Z)"
        m = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if not m:
            return ""
        return m.group(1).strip()

    # --- Context ---
    focus = _get("Focus")
    if not focus:
        raise ValueError("Missing required field: context.focus")
    target_role = _get("Target Role")
    if not target_role:
        raise ValueError("Missing required field: context.target_role")
    seniority = _get("Seniority")
    if not seniority:
        raise ValueError("Missing required field: context.seniority")
    primary_stack = _get("Primary Stack")
    if not primary_stack:
        raise ValueError("Missing required field: context.primary_stack")
    location = _get("Location")
    if not location:
        raise ValueError("Missing required field: context.location")

    context = Context(
        focus=focus,
        target_role=target_role,
        seniority=seniority,
        primary_stack=primary_stack,
        location=location,
        open_to_remote=_get_bool("Open to Remote?", True),
        activity_frequency=_get("LinkedIn Activity Frequency", ""),
    )

    # --- Profile ---
    headline = _get("Current Headline")
    if not headline:
        raise ValueError("Missing required field: profile.headline")

    # Extract About section
    about_section = _get_section("PROFILE")
    about_match = re.search(
        r"\*\*About Section\*\*.*?:\s*\n(.*?)(?=\n\*\*|\Z)", about_section, re.DOTALL | re.IGNORECASE
    )
    about_text = about_match.group(1).strip() if about_match else ""

    # Featured items
    featured_raw = _get("Featured Items", "none")
    featured = (
        []
        if featured_raw.lower() in ("none", "")
        else [f.strip() for f in featured_raw.split("\n") if f.strip()]
    )

    profile = Profile(
        headline=headline,
        about=about_text,
        location_shown=_get("Location Shown on Profile", ""),
        photo=_get_bool("Profile Photo?"),
        banner=_get_bool("Custom Banner?"),
        featured=featured,
        has_open_to_work=_get_bool("Open to Work banner enabled?"),
        has_blue_check=_get_bool("LinkedIn Premium / Blue Check?"),
    )

    # --- Skills ---
    skills_section = _get_section("SKILLS")
    skills: list[str] = []
    for line in skills_section.splitlines():
        line = line.strip().lstrip("-•*").strip()
        if line and not line.startswith("#"):
            skills.append(line)

    # --- Experience ---
    exp_section = _get_section("EXPERIENCE")
    experiences = _parse_experiences(exp_section)

    # --- Certifications ---
    cert_section = _get_section("CERTIFICATIONS")
    certifications = _parse_certifications(cert_section)

    # --- Recommendations ---
    rec_section = _get_section("RECOMMENDATIONS")
    recommendations = _parse_recommendations(rec_section)

    # --- Reference JDs ---
    jd_section = _get_section("REFERENCE JOB DESCRIPTIONS")
    reference_jds = _parse_jds(jd_section)

    return QuestionnaireInput(
        context=context,
        profile=profile,
        experiences=experiences,
        skills=skills,
        certifications=certifications,
        recommendations=recommendations,
        reference_jds=reference_jds,
    )


def _parse_experiences(section_text: str) -> list[Experience]:
    """Parse experience blocks from the EXPERIENCE section."""
    experiences: list[Experience] = []
    # Split by ### Experience N
    blocks = re.split(r"###\s+Experience\s+\d+", section_text, flags=re.IGNORECASE)
    for block in blocks:
        block = block.strip()
        if not block:
            continue

        def _field(label: str) -> str:
            m = re.search(
                rf"\*\*{re.escape(label)}(?::)?\*\*\s*:?[ \t]*(.+)",
                block,
            )
            return m.group(1).strip() if m else ""

        company = _field("Company")
        title = _field("Title")
        if not company or not title:
            continue
        duration = _field("Duration")

        desc_match = re.search(
            r"\*\*Description(?::)?\*\*\s*:?[ \t]*\n(.*?)(?=\n\*\*|\Z)",
            block,
            re.DOTALL,
        )
        description = desc_match.group(1).strip() if desc_match else ""

        experiences.append(
            Experience(company=company, title=title, duration=duration, description=description)
        )
    return experiences


def _parse_certifications(section_text: str) -> list[Certification]:
    """Parse certifications from the CERTIFICATIONS section."""
    certs: list[Certification] = []
    for line in section_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or re.fullmatch(r"-+", line):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 1:
            continue
        name = parts[0]
        issuer = parts[1] if len(parts) > 1 else ""
        year = parts[2] if len(parts) > 2 else ""
        expired = parts[3].lower() in ("yes", "true") if len(parts) > 3 else False
        certs.append(Certification(name=name, issuer=issuer, year=year, expired=expired))
    return certs


def _parse_recommendations(section_text: str) -> list[Recommendation]:
    """Parse recommendations from the RECOMMENDATIONS section."""
    recs: list[Recommendation] = []
    for line in section_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or re.fullmatch(r"-+", line):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 1:
            continue
        author = parts[0]
        relationship = parts[1] if len(parts) > 1 else ""
        summary = parts[2] if len(parts) > 2 else ""
        recs.append(Recommendation(author=author, relationship=relationship, summary=summary))
    return recs


def _parse_jds(section_text: str) -> list[str]:
    """Parse reference job descriptions, truncating if too long."""
    # Remove comment lines first, then split only on dedicated separator lines.
    cleaned_lines = [
        ln for ln in section_text.splitlines() if not ln.strip().startswith("#")
    ]
    cleaned = "\n".join(cleaned_lines).strip()

    if not cleaned:
        return []

    jds_raw = re.split(r"\n\s*---JD---\s*\n", cleaned, flags=re.IGNORECASE)
    jds: list[str] = []
    for jd in jds_raw:
        jd = jd.strip()
        if not jd:
            continue
        if len(jd) > _MAX_JD_CHARS:
            click.echo(
                f"Warning: JD truncated from {len(jd)} to {_MAX_JD_CHARS} chars.",
                err=True,
            )
            jd = jd[:_MAX_JD_CHARS]
        jds.append(jd)
    return jds[:5]  # max 5 JDs
