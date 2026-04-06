from __future__ import annotations

"""Playwright end-to-end tests for the React dashboard.

These tests spin up the Starlette server in a background thread with a
pre-baked analysis fixture, then drive a real Chromium browser through the
main dashboard workflows:

  - Dashboard renders score and sections from analysis data
  - Checking off an action updates the progress bar
  - All actions checked → Export button becomes enabled
  - Export modal opens and shows format options
  - Boolean simulation tab shows the query table
  - Keywords tab shows keyword chips
  - Before/After tab shows a diff when an action has user text

Run only these tests:
    pytest tests/test_dashboard_playwright.py -m playwright

Skip these tests (headless browser not available):
    pytest tests/ -m "not playwright"
"""

import json
import threading
import time
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# pytest marks
# ---------------------------------------------------------------------------

pytestmark = pytest.mark.playwright

# ---------------------------------------------------------------------------
# Server fixture — spins up the app with the sample analysis on a random port
# ---------------------------------------------------------------------------

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="module")
def live_server(tmp_path_factory):
    """Start a live Starlette server backed by the sample analysis fixture.

    Yields the base URL string, e.g. ``http://127.0.0.1:54321``.
    """
    import socket

    import uvicorn

    import server.app as app_module

    # Prepare a temp output dir with the sample analysis
    output_dir = tmp_path_factory.mktemp("output")
    analysis_file = output_dir / "analysis_result.json"
    analysis_data = json.loads((FIXTURES_DIR / "sample_analysis.json").read_text(encoding="utf-8"))
    analysis_file.write_text(json.dumps(analysis_data), encoding="utf-8")

    # Patch the module-level paths used by the server
    original_analysis = app_module._ANALYSIS_FILE
    original_output = app_module._OUTPUT_DIR
    app_module._ANALYSIS_FILE = analysis_file
    app_module._OUTPUT_DIR = output_dir

    # Find a free port
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    config = uvicorn.Config(
        app=app_module.create_app(),
        host="127.0.0.1",
        port=port,
        log_level="error",
    )
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    # Wait until the server is accepting connections
    for _ in range(40):
        try:
            import httpx

            httpx.get(f"http://127.0.0.1:{port}/api/analysis", timeout=1)
            break
        except Exception:
            time.sleep(0.1)

    yield f"http://127.0.0.1:{port}"

    server.should_exit = True
    thread.join(timeout=5)

    # Restore patched paths
    app_module._ANALYSIS_FILE = original_analysis
    app_module._OUTPUT_DIR = original_output


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _load_analysis() -> dict:
    return json.loads((FIXTURES_DIR / "sample_analysis.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_dashboard_loads_and_shows_score(live_server: str, page) -> None:
    """Dashboard renders, shows the current score from analysis fixture."""
    page.goto(live_server)
    # Wait for React to mount
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    # Score board should show current score (62 from fixture)
    page.wait_for_selector("text=62", timeout=8_000)
    # And projected score (85)
    page.wait_for_selector("text=85", timeout=5_000)


def test_section_titles_rendered(live_server: str, page) -> None:
    """All section titles from the analysis fixture appear in the DOM."""
    page.goto(live_server)
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    analysis = _load_analysis()
    for section in analysis["sections"]:
        page.wait_for_selector(f"text={section['title']}", timeout=8_000)


def test_top3_actions_block_visible(live_server: str, page) -> None:
    """Top 3 Priority Actions block is rendered."""
    page.goto(live_server)
    page.wait_for_selector("text=Top 3 Priority Actions", timeout=10_000)


def test_progress_bar_starts_at_zero(live_server: str, page) -> None:
    """Progress bar shows 0 completed on fresh load (no localStorage)."""
    page.goto(live_server)
    # Clear any localStorage state from previous runs
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    analysis = _load_analysis()
    total = sum(len(s["actions"]) for s in analysis["sections"])
    page.wait_for_selector(f"text=0/{total} actions completed", timeout=8_000)


def test_checking_action_updates_progress(live_server: str, page) -> None:
    """Ticking one action checkbox increments the progress counter."""
    page.goto(live_server)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    # Click the first checkbox
    first_checkbox = page.locator('input[type="checkbox"]').first
    first_checkbox.check()

    analysis = _load_analysis()
    total = sum(len(s["actions"]) for s in analysis["sections"])
    page.wait_for_selector(f"text=1/{total} actions completed", timeout=5_000)


def test_export_button_disabled_until_all_done(live_server: str, page) -> None:
    """Export button is disabled when not all actions are complete."""
    page.goto(live_server)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    export_btn = page.locator("button", has_text="Export for Re-Analysis")
    assert export_btn.get_attribute("aria-disabled") == "true" or export_btn.is_disabled()


def test_export_button_enabled_when_all_done(live_server: str, page) -> None:
    """Export button becomes enabled once all checkboxes are ticked."""
    page.goto(live_server)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    # Check all checkboxes
    checkboxes = page.locator('input[type="checkbox"]').all()
    for cb in checkboxes:
        if not cb.is_checked():
            cb.check()

    export_btn = page.locator("button", has_text="Export for Re-Analysis")
    page.wait_for_function(
        "() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Export for Re-Analysis')); return b && !b.disabled; }",
        timeout=5_000,
    )
    assert not export_btn.is_disabled()


def test_export_modal_opens(live_server: str, page) -> None:
    """Clicking enabled Export button opens the export modal."""
    page.goto(live_server)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    for cb in page.locator('input[type="checkbox"]').all():
        if not cb.is_checked():
            cb.check()

    export_btn = page.locator("button", has_text="Export for Re-Analysis")
    page.wait_for_function(
        "() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Export for Re-Analysis')); return b && !b.disabled; }",
        timeout=5_000,
    )
    export_btn.click()

    page.wait_for_selector("text=Export for Re-Analysis", timeout=5_000)
    # Format radio buttons should be visible
    page.wait_for_selector("text=JSON (recommended)", timeout=3_000)
    page.wait_for_selector("text=Markdown", timeout=3_000)


def test_keywords_tab(live_server: str, page) -> None:
    """Keywords tab shows present/missing/recommended keyword sections."""
    page.goto(live_server)
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    page.locator("button", has_text="Keywords").click()
    page.wait_for_selector("text=Already in your profile", timeout=5_000)
    page.wait_for_selector("text=High-value keywords missing", timeout=3_000)
    page.wait_for_selector("text=Recommended additions", timeout=3_000)


def test_boolean_simulation_tab(live_server: str, page) -> None:
    """Boolean simulation tab renders the query table."""
    page.goto(live_server)
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    page.locator("button", has_text="Boolean Search").click()
    page.wait_for_selector("text=Search Query", timeout=5_000)

    analysis = _load_analysis()
    for item in analysis["boolean_simulation"]:
        # Match query text in table cells robustly even with embedded quotes
        page.locator("td", has_text=item["query"]).first.wait_for(timeout=5_000)


def test_before_after_tab_empty_initially(live_server: str, page) -> None:
    """Before/After tab shows the empty-state message when no actions have text."""
    page.goto(live_server)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    page.locator("button", has_text="Before/After").click()
    page.wait_for_selector("text=Complete actions and paste your updates", timeout=5_000)


def test_before_after_shows_diff_after_completing_action(live_server: str, page) -> None:
    """Filling textarea + checking an action makes it appear in Before/After."""
    page.goto(live_server)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_selector("text=LinkedIn Profile Optimizer", timeout=10_000)

    # Fill in the first textarea
    first_textarea = page.locator("textarea").first
    first_textarea.fill("My updated headline text")

    # Check the first action
    page.locator('input[type="checkbox"]').first.check()

    # Navigate to Before/After
    page.locator("button", has_text="Before/After").click()
    page.wait_for_selector("text=My updated headline text", timeout=5_000)


def test_no_analysis_shows_friendly_message(page, tmp_path_factory, monkeypatch) -> None:
    """When /api/analysis returns 404, a friendly message is shown."""
    import socket
    import threading
    import time

    import uvicorn

    import server.app as app_module

    output_dir = tmp_path_factory.mktemp("empty_output")
    original = app_module._ANALYSIS_FILE
    app_module._ANALYSIS_FILE = output_dir / "nonexistent.json"

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    config = uvicorn.Config(app=app_module.create_app(), host="127.0.0.1", port=port, log_level="error")
    srv = uvicorn.Server(config)
    t = threading.Thread(target=srv.run, daemon=True)
    t.start()

    for _ in range(40):
        try:
            import httpx
            httpx.get(f"http://127.0.0.1:{port}/api/analysis", timeout=1)
            break
        except Exception:
            time.sleep(0.1)

    page.goto(f"http://127.0.0.1:{port}")
    page.wait_for_selector("text=No analysis found", timeout=10_000)

    srv.should_exit = True
    t.join(timeout=5)
    app_module._ANALYSIS_FILE = original
