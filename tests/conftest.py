from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pytest


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def event_loop_policy():
    """Use selector event loop policy on Windows for test compatibility.

    Playwright and asyncio-based tests can conflict under ProactorEventLoop
    during teardown; SelectorEventLoopPolicy is more stable for this suite.
    """
    if hasattr(asyncio, "WindowsSelectorEventLoopPolicy"):
        return asyncio.WindowsSelectorEventLoopPolicy()
    return asyncio.get_event_loop_policy()


# ---------------------------------------------------------------------------
# Fixture helper loaders
# ---------------------------------------------------------------------------


@pytest.fixture()
def sample_analysis_data() -> dict:
    """Return the parsed sample analysis fixture."""
    return json.loads((FIXTURES_DIR / "sample_analysis.json").read_text(encoding="utf-8"))


@pytest.fixture()
def sample_keywords_data() -> dict:
    """Return the parsed sample keywords fixture."""
    return json.loads((FIXTURES_DIR / "sample_keywords.json").read_text(encoding="utf-8"))


@pytest.fixture()
def sample_questionnaire_md() -> str:
    """Return the questionnaire template content as a string."""
    return (Path(__file__).parent.parent / "templates" / "questionnaire_template.md").read_text(
        encoding="utf-8"
    )
