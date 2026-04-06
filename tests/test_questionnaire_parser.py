from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from models.questionnaire import QuestionnaireInput


class TestQuestionnaireParserMarkdown:
    """Tests for parsing the questionnaire .md format."""

    def test_parses_template_successfully(self, tmp_path: Path, sample_questionnaire_md: str) -> None:
        f = tmp_path / "q.md"
        f.write_text(sample_questionnaire_md, encoding="utf-8")
        from parsers.questionnaire_parser import parse_questionnaire

        result = parse_questionnaire(str(f))
        assert isinstance(result, QuestionnaireInput)
        assert result.context.focus == "Full Stack"
        assert result.context.target_role == "Senior Software Engineer"

    def test_missing_focus_exits(self, tmp_path: Path) -> None:
        md = textwrap.dedent("""
            ## CONTEXT
            **Target Role:** Senior Engineer
            **Seniority:** Senior
            **Primary Stack:** Python
            **Location:** Remote
            ## PROFILE
            **Current Headline:** Engineer | Python
        """)
        f = tmp_path / "bad.md"
        f.write_text(md, encoding="utf-8")
        from parsers.questionnaire_parser import parse_questionnaire

        with pytest.raises(SystemExit):
            parse_questionnaire(str(f))

    def test_missing_headline_exits(self, tmp_path: Path) -> None:
        md = textwrap.dedent("""
            ## CONTEXT
            **Focus:** Backend
            **Target Role:** Engineer
            **Seniority:** Senior
            **Primary Stack:** Python
            **Location:** Remote
            ## PROFILE
        """)
        f = tmp_path / "bad.md"
        f.write_text(md, encoding="utf-8")
        from parsers.questionnaire_parser import parse_questionnaire

        with pytest.raises(SystemExit):
            parse_questionnaire(str(f))

    def test_parses_experiences(self, tmp_path: Path, sample_questionnaire_md: str) -> None:
        f = tmp_path / "q.md"
        f.write_text(sample_questionnaire_md, encoding="utf-8")
        from parsers.questionnaire_parser import parse_questionnaire

        result = parse_questionnaire(str(f))
        assert len(result.experiences) >= 1
        assert result.experiences[0].company == "Acme Corp"

    def test_parses_certifications(self, tmp_path: Path, sample_questionnaire_md: str) -> None:
        f = tmp_path / "q.md"
        f.write_text(sample_questionnaire_md, encoding="utf-8")
        from parsers.questionnaire_parser import parse_questionnaire

        result = parse_questionnaire(str(f))
        assert len(result.certifications) >= 1
        assert "AWS" in result.certifications[0].name

    def test_jd_truncated_if_too_long(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        long_jd = "x" * 6000
        md = textwrap.dedent(f"""
            ## CONTEXT
            **Focus:** Backend
            **Target Role:** Engineer
            **Seniority:** Senior
            **Primary Stack:** Python
            **Location:** Remote
            ## PROFILE
            **Current Headline:** Python Engineer
            ## REFERENCE JOB DESCRIPTIONS
            {long_jd}
        """)
        f = tmp_path / "q.md"
        f.write_text(md, encoding="utf-8")
        from parsers.questionnaire_parser import parse_questionnaire

        result = parse_questionnaire(str(f))
        assert all(len(jd) <= 5000 for jd in result.reference_jds)


class TestQuestionnaireParserJSON:
    """Tests for parsing questionnaire JSON format."""

    def test_parses_valid_json(self, tmp_path: Path) -> None:
        data = {
            "context": {
                "focus": "Backend",
                "target_role": "Senior Engineer",
                "seniority": "Senior",
                "primary_stack": "Python",
                "location": "Remote",
            },
            "profile": {"headline": "Python Engineer | Backend"},
        }
        import json

        f = tmp_path / "q.json"
        f.write_text(json.dumps(data), encoding="utf-8")
        from parsers.questionnaire_parser import parse_questionnaire

        result = parse_questionnaire(str(f))
        assert result.context.focus == "Backend"


class TestInputDetector:
    """Tests for detect_input_type."""

    def test_md_file(self, tmp_path: Path) -> None:
        f = tmp_path / "q.md"
        f.write_text("# test", encoding="utf-8")
        from parsers.input_detector import InputType, detect_input_type

        assert detect_input_type(str(f)) == InputType.QUESTIONNAIRE_MD

    def test_json_reanalysis(self, tmp_path: Path) -> None:
        import json

        f = tmp_path / "r.json"
        f.write_text(json.dumps({"type": "re-analysis"}), encoding="utf-8")
        from parsers.input_detector import InputType, detect_input_type

        assert detect_input_type(str(f)) == InputType.REANALYSIS

    def test_json_questionnaire(self, tmp_path: Path) -> None:
        import json

        f = tmp_path / "q.json"
        f.write_text(json.dumps({"context": {}}), encoding="utf-8")
        from parsers.input_detector import InputType, detect_input_type

        assert detect_input_type(str(f)) == InputType.QUESTIONNAIRE_JSON

    def test_unsupported_extension_raises(self, tmp_path: Path) -> None:
        f = tmp_path / "q.csv"
        f.write_text("data", encoding="utf-8")
        from parsers.input_detector import detect_input_type

        with pytest.raises(ValueError, match="Unsupported"):
            detect_input_type(str(f))
