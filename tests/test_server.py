from __future__ import annotations

import json

import pytest
from starlette.testclient import TestClient

from server.app import create_app


@pytest.fixture()
def client() -> TestClient:
    return TestClient(create_app())


@pytest.fixture()
def client_with_analysis(tmp_path: pytest.TempPathFactory, sample_analysis_data: dict, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """TestClient with a mock analysis_result.json on disk."""
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    analysis_file = output_dir / "analysis_result.json"
    analysis_file.write_text(json.dumps(sample_analysis_data), encoding="utf-8")

    import server.app as app_module

    monkeypatch.setattr(app_module, "_ANALYSIS_FILE", analysis_file)
    monkeypatch.setattr(app_module, "_OUTPUT_DIR", output_dir)
    return TestClient(create_app())


class TestGetAnalysis:
    def test_returns_404_when_no_file(self, client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
        import server.app as app_module

        monkeypatch.setattr(app_module, "_ANALYSIS_FILE", tmp_path / "nonexistent.json")
        resp = TestClient(create_app()).get("/api/analysis")
        assert resp.status_code == 404

    def test_returns_analysis_data(self, client_with_analysis: TestClient, sample_analysis_data: dict) -> None:
        resp = client_with_analysis.get("/api/analysis")
        assert resp.status_code == 200
        data = resp.json()
        assert data["scores"]["current_total"] == sample_analysis_data["scores"]["current_total"]


class TestPostExport:
    def _valid_payload(self) -> dict:
        return {
            "type": "re-analysis",
            "previous_score": 62,
            "changes_made": [],
            "updated_profile": {"headline": "Updated Headline | Python | Senior"},
            "original_analysis": {},
            "context": {
                "focus": "Full Stack",
                "target_role": "Senior Software Engineer",
                "seniority": "Senior",
                "primary_stack": "Python",
                "location": "Remote",
            },
        }

    def test_saves_valid_payload(
        self,
        tmp_path,
        monkeypatch: pytest.MonkeyPatch,
        sample_analysis_data: dict,
    ) -> None:
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        import server.app as app_module

        monkeypatch.setattr(app_module, "_OUTPUT_DIR", output_dir)
        monkeypatch.setattr(app_module, "_ANALYSIS_FILE", output_dir / "analysis_result.json")

        resp = TestClient(create_app()).post("/api/export", json=self._valid_payload())
        assert resp.status_code == 200
        assert (output_dir / "re-analysis_input.json").exists()

    def test_rejects_invalid_json_body(self, client: TestClient) -> None:
        resp = client.post("/api/export", content="not json", headers={"Content-Type": "application/json"})
        assert resp.status_code == 400

    def test_rejects_wrong_type(self, client: TestClient) -> None:
        payload = self._valid_payload()
        payload["type"] = "wrong-type"
        resp = client.post("/api/export", json=payload)
        assert resp.status_code == 400
