from __future__ import annotations

import json
from pathlib import Path

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

_OUTPUT_DIR = Path("output")
_ANALYSIS_FILE = _OUTPUT_DIR / "analysis_result.json"
_WEB_DIR = Path("web")


async def get_analysis(request: Request) -> JSONResponse:
    """GET /api/analysis — return analysis_result.json contents."""
    if not _ANALYSIS_FILE.exists():
        return JSONResponse(
            {"detail": "No analysis found. Run `python main.py analyze` first."},
            status_code=404,
        )
    try:
        data = json.loads(_ANALYSIS_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        return JSONResponse(
            {"detail": f"Failed to read analysis file: {exc}"},
            status_code=500,
        )
    return JSONResponse(data)


async def post_export(request: Request) -> JSONResponse:
    """POST /api/export — save re-analysis input JSON to output/."""
    from pydantic import ValidationError

    from models.reanalysis import ReAnalysisInput

    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"detail": "Invalid JSON body."}, status_code=400)

    try:
        ReAnalysisInput.model_validate(body)
    except ValidationError as exc:
        return JSONResponse(
            {"detail": "Validation failed.", "errors": exc.errors()},
            status_code=400,
        )

    _OUTPUT_DIR.mkdir(exist_ok=True)
    output_path = _OUTPUT_DIR / "re-analysis_input.json"
    try:
        output_path.write_text(json.dumps(body, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError as exc:
        return JSONResponse(
            {"detail": f"Failed to save file: {exc}"},
            status_code=500,
        )

    return JSONResponse({"status": "saved", "path": str(output_path)})


async def index(request: Request) -> FileResponse:
    """Serve the React app entry point."""
    return FileResponse(str(_WEB_DIR / "index.html"))


def create_app() -> Starlette:
    """Create and return the Starlette ASGI application.

    Returns:
        Configured Starlette app instance.
    """
    routes = [
        Route("/api/analysis", endpoint=get_analysis, methods=["GET"]),
        Route("/api/export", endpoint=post_export, methods=["POST"]),
        Mount("/styles", app=StaticFiles(directory=str(_WEB_DIR / "styles")), name="styles"),
        Mount("/components", app=StaticFiles(directory=str(_WEB_DIR / "components")), name="components"),
        # app.jsx served as a static file too
        Route("/app.jsx", endpoint=lambda r: FileResponse(str(_WEB_DIR / "app.jsx"))),
        Route("/", endpoint=index),
    ]

    return Starlette(routes=routes)
