from __future__ import annotations

import shutil
from pathlib import Path


class QuestionnaireGenerator:
    """Generates a questionnaire file from the built-in template.

    The template is copied to output/questionnaire.md for the user to fill in.
    """

    TEMPLATE_PATH = Path("templates") / "questionnaire_template.md"
    OUTPUT_PATH = Path("output") / "questionnaire.md"

    def generate(self) -> Path:
        """Copy the questionnaire template to the output directory.

        Returns:
            Path to the created questionnaire file.

        Raises:
            FileNotFoundError: If the template file is missing.
        """
        if not self.TEMPLATE_PATH.exists():
            raise FileNotFoundError(
                f"Template not found: {self.TEMPLATE_PATH}. "
                "Ensure the templates/ directory is intact."
            )
        self.OUTPUT_PATH.parent.mkdir(exist_ok=True)
        shutil.copy(self.TEMPLATE_PATH, self.OUTPUT_PATH)
        return self.OUTPUT_PATH
