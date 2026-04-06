from __future__ import annotations

import json
from enum import Enum
from pathlib import Path


class InputType(Enum):
    """Discriminates between questionnaire and re-analysis inputs."""

    QUESTIONNAIRE_MD = "questionnaire_md"
    QUESTIONNAIRE_JSON = "questionnaire_json"
    REANALYSIS = "reanalysis"


def detect_input_type(file_path: str) -> InputType:
    """Detect the input file type by extension and content.

    Args:
        file_path: Path to the input file.

    Returns:
        InputType enum value.

    Raises:
        ValueError: If the file type cannot be determined.
    """
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".md":
        return InputType.QUESTIONNAIRE_MD

    if suffix == ".json":
        try:
            raw = path.read_text(encoding="utf-8")
            data = json.loads(raw)
        except (json.JSONDecodeError, OSError):
            return InputType.QUESTIONNAIRE_JSON

        if isinstance(data, dict) and data.get("type") == "re-analysis":
            return InputType.REANALYSIS
        return InputType.QUESTIONNAIRE_JSON

    raise ValueError(
        f"Unsupported file type: '{suffix}'. Expected .md or .json"
    )
