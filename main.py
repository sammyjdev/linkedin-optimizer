from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import click


@click.group()
def cli() -> None:
    """LinkedIn Profile Optimizer — Analyze and optimize your LinkedIn profile."""


@cli.command()
def init() -> None:
    """Generate a questionnaire template for profile analysis."""
    from agents.questionnaire_generator import QuestionnaireGenerator

    generator = QuestionnaireGenerator()
    output_path = generator.generate()
    click.echo(f"Questionnaire created: {output_path}")
    click.echo("Fill it in and run: python main.py analyze output/questionnaire_filled.md")


@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
def analyze(input_file: str) -> None:
    """Analyze a filled questionnaire or re-analysis input."""
    asyncio.run(_analyze(input_file))


async def _analyze(input_file: str) -> None:
    """Run the full analysis pipeline asynchronously."""
    from pathlib import Path

    from clients.openrouter import (
        AuthenticationError,
        InsufficientCreditsError,
        InvalidResponseError,
        ModelUnavailableError,
        OpenRouterClient,
        RateLimitError,
    )
    from config import get_settings
    from parsers.input_detector import InputType, detect_input_type

    settings = get_settings()

    input_type = detect_input_type(input_file)
    click.echo(f"Detected input type: {input_type.value}")

    try:
        async with OpenRouterClient(api_key=settings.openrouter_api_key) as client:
            if input_type == InputType.REANALYSIS:
                await _run_reanalysis(client, settings, input_file)
            else:
                await _run_initial_analysis(client, settings, input_file)
    except AuthenticationError:
        click.echo("Invalid API key. Check your OPENROUTER_API_KEY in .env", err=True)
        sys.exit(1)
    except RateLimitError:
        click.echo("Rate limit exceeded. Wait a moment and try again.", err=True)
        sys.exit(1)
    except ModelUnavailableError as exc:
        click.echo(f"Model is temporarily unavailable. Try again later. ({exc})", err=True)
        sys.exit(1)
    except InvalidResponseError:
        click.echo("The AI returned an unexpected response. Try running again.", err=True)
        sys.exit(1)
    except Exception as exc:
        from pydantic import ValidationError

        if isinstance(exc, ValidationError):
            click.echo(
                "The AI response did not match the expected format. Try running again.", err=True
            )
        else:
            click.echo(f"Unexpected error: {exc}", err=True)
        sys.exit(1)


async def _run_initial_analysis(client: object, settings: object, input_file: str) -> None:
    """Parse questionnaire, run keyword research and profile analysis."""
    import json
    from pathlib import Path

    from agents.keyword_researcher import KeywordResearcher
    from agents.profile_analyzer import ProfileAnalyzer
    from parsers.questionnaire_parser import parse_questionnaire

    click.echo("Parsing questionnaire...")
    questionnaire = parse_questionnaire(input_file)

    click.echo(f"Running keyword research with {settings.keyword_research_model}...")
    researcher = KeywordResearcher(client=client, model=settings.keyword_research_model)
    keywords = await researcher.research(
        focus=questionnaire.context.focus,
        target_role=questionnaire.context.target_role,
        primary_stack=questionnaire.context.primary_stack,
        reference_jds=questionnaire.reference_jds,
    )

    click.echo(f"Running profile analysis with {settings.profile_analysis_model}...")
    analyzer = ProfileAnalyzer(client=client, model=settings.profile_analysis_model)
    result = await analyzer.analyze(questionnaire=questionnaire, keywords=keywords)

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "analysis_result.json"
    output_path.write_text(result.model_dump_json(indent=2), encoding="utf-8")

    click.echo(f"Analysis complete! Results saved to: {output_path}")
    click.echo(f"Current score: {result.scores.current_total}/100")
    click.echo(f"Projected score: {result.scores.projected_total}/100")
    click.echo("Run: python main.py serve")


async def _run_reanalysis(client: object, settings: object, input_file: str) -> None:
    """Run comparative re-analysis from a dashboard export."""
    import json
    from pathlib import Path

    from agents.keyword_researcher import KeywordResearcher
    from agents.profile_analyzer import ProfileAnalyzer
    from models.reanalysis import ReAnalysisInput
    from models.questionnaire import QuestionnaireInput

    click.echo("Parsing re-analysis input...")
    raw = Path(input_file).read_text(encoding="utf-8")
    reanalysis = ReAnalysisInput.model_validate_json(raw)

    # Build a QuestionnaireInput from re-analysis data
    questionnaire = QuestionnaireInput(
        context=reanalysis.context,
        profile=reanalysis.updated_profile,
        experiences=reanalysis.original_analysis.get("experiences", []),
        skills=reanalysis.original_analysis.get("skills", []),
        certifications=reanalysis.original_analysis.get("certifications", []),
        recommendations=reanalysis.original_analysis.get("recommendations", []),
        reference_jds=reanalysis.original_analysis.get("reference_jds", []),
    )

    click.echo(f"Running keyword research with {settings.keyword_research_model}...")
    researcher = KeywordResearcher(client=client, model=settings.keyword_research_model)
    keywords = await researcher.research(
        focus=questionnaire.context.focus,
        target_role=questionnaire.context.target_role,
        primary_stack=questionnaire.context.primary_stack,
        reference_jds=questionnaire.reference_jds,
    )

    click.echo(f"Running re-analysis with {settings.profile_analysis_model}...")
    analyzer = ProfileAnalyzer(client=client, model=settings.profile_analysis_model)
    result = await analyzer.analyze(
        questionnaire=questionnaire,
        keywords=keywords,
        reanalysis_context=reanalysis,
    )

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "analysis_result.json"
    output_path.write_text(result.model_dump_json(indent=2), encoding="utf-8")

    click.echo(f"Re-analysis complete! Results saved to: {output_path}")
    click.echo(f"Previous score: {reanalysis.previous_score}/100")
    click.echo(f"New score: {result.scores.current_total}/100")
    click.echo("Run: python main.py serve")


@cli.command()
@click.option("--port", default=None, type=int, help="Port to serve on (default from .env or 3000)")
def serve(port: int | None) -> None:
    """Start the interactive dashboard server."""
    import os

    from config import get_settings

    settings = get_settings()
    server_port = port or settings.port

    click.echo(f"Starting dashboard at http://127.0.0.1:{server_port}")
    click.echo("Press Ctrl+C to stop.")

    try:
        import uvicorn
        from server.app import create_app

        app = create_app()
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=server_port,
            log_level="warning",
        )
    except OSError as exc:
        if "address already in use" in str(exc).lower() or exc.errno == 10048:
            click.echo(
                f"Port {server_port} is in use. Set PORT=xxxx in .env or use --port.",
                err=True,
            )
        else:
            click.echo(f"Server error: {exc}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()
