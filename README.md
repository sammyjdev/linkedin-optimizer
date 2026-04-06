# LinkedIn Profile Optimizer

CLI + Web tool that analyzes a LinkedIn profile and generates optimization recommendations using LLM agents via the [OpenRouter](https://openrouter.ai) API.

**Flow:**

1. **`init`** — Generate a questionnaire for you to fill in with your profile data
2. **`analyze`** — Send the filled questionnaire through a Perplexity (keyword research) + Claude (profile analysis) pipeline
3. **`serve`** — Start a local React dashboard with an interactive checklist, scores, keyword visualization, and boolean search simulation

---

## Requirements

- Python 3.11+
- An [OpenRouter](https://openrouter.ai) API key with credits for `perplexity/sonar-pro` and `anthropic/claude-opus-4-5`

---

## Setup

### 1. Clone & create virtualenv

```bash
git clone <repo-url>
cd linkedin-optimizer
python -m venv .venv
```

### 2. Activate the virtualenv

```bash
# macOS / Linux
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Windows (cmd)
.venv\Scripts\activate.bat

# Windows (Git Bash)
source .venv/Scripts/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and set your OpenRouter API key:

```env
OPENROUTER_API_KEY=sk-or-your-key-here
```

> Or just run `make setup` to do steps 2–4 automatically (see [Makefile](#makefile-commands) below).

---

## Usage

### Step 1 — Generate the questionnaire

```bash
python main.py init
```

This creates `output/questionnaire.md`. Open it and fill in your LinkedIn profile data, target role, job descriptions, etc.

### Step 2 — Run the analysis

```bash
python main.py analyze output/questionnaire.md
```

This calls Perplexity for keyword research and Claude for profile analysis, writing the result to `output/analysis_result.json`.

### Step 3 — View the dashboard

```bash
python main.py serve
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## Re-analysis after making changes

After completing actions in the dashboard, use the **Export** button to download a `re-analysis_input.json` file. Then:

```bash
python main.py analyze output/re-analysis_input.json
```

This runs a comparative re-analysis and updates `output/analysis_result.json`. Refresh the dashboard to see updated scores.

---

## Makefile Commands

| Command         | Description                                                           |
| --------------- | --------------------------------------------------------------------- |
| `make setup`    | Create `.env` from example and install dependencies                   |
| `make init`     | Generate `output/questionnaire.md`                                    |
| `make analyze`  | Run the analysis pipeline (`FILE=output/questionnaire.md` by default) |
| `make serve`    | Start the dashboard at `localhost:3000`                               |
| `make test`     | Run unit tests (excludes Playwright)                                  |
| `make test-e2e` | Run Playwright E2E browser tests                                      |
| `make test-all` | Run unit tests + Playwright E2E tests                                 |
| `make install`  | Install/update Python dependencies                                    |
| `make clean`    | Remove `output/`, `__pycache__`, `.pytest_cache`                      |

**Examples:**

```bash
# Full first-time setup
make setup

# Generate questionnaire, run analysis, serve dashboard
make init
# ... fill output/questionnaire.md ...
make analyze
make serve

# Analyze a specific file (re-analysis)
make analyze FILE=output/re-analysis_input.json

# Run tests
make test
make test-e2e
```

---

## Project Structure

```
linkedin-optimizer/
├── main.py                 # CLI entry point (init, analyze, serve)
├── config.py               # Settings via Pydantic (loads .env)
├── clients/
│   └── openrouter.py       # Shared async HTTP client
├── agents/
│   ├── questionnaire_generator.py
│   ├── keyword_researcher.py
│   └── profile_analyzer.py
├── models/                 # Pydantic data models
├── parsers/                # Questionnaire & input parsers
├── prompts/                # LLM prompt templates
├── server/
│   └── app.py              # Starlette ASGI app
├── templates/
│   └── questionnaire_template.md
├── web/                    # React app (CDN, no build step)
│   ├── index.html
│   ├── app.jsx
│   ├── components/
│   └── styles/
├── tests/
│   ├── fixtures/
│   └── test_*.py
└── output/                 # Generated files (gitignored)
```

---

## Running Tests

```bash
# Unit tests only (default)
pytest tests/

# Playwright E2E tests (requires Chromium)
pytest tests/test_dashboard_playwright.py -m playwright

# All tests
pytest tests/ -m "not playwright" && pytest tests/test_dashboard_playwright.py -m playwright
```

> **Note:** Playwright tests are excluded from the default `pytest` run due to a Windows event loop conflict between `pytest-asyncio` and `pytest-playwright`. They must be run as a separate command.

### Install Playwright browser (first time only)

```bash
playwright install chromium
```

---

## Security Notes

- The server binds to `127.0.0.1` only — your profile data never leaves localhost.
- Never commit your `.env` file — it is gitignored.
- The `output/` directory is gitignored — analysis results containing personal data are never committed.
