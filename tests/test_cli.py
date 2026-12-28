"""Tests for the zero-dependency `ai-gov` CLI."""

import json
from pathlib import Path
from typing import Any

from ai_governance_kit.cli import main

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_REGISTRY = REPO_ROOT / "templates" / "mcp-registry" / "mcp-registry.example.json"
TEMPLATE_CHECKLIST = REPO_ROOT / "templates" / "checklist-v1" / "checklist.json"
METADATA_EXAMPLE = (
    REPO_ROOT
    / "templates"
    / "ai-basic-act-art31"
    / "generated-content-metadata.example.json"
)


def _write_json(path: Path, payload: Any) -> Path:
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_validate_registry_example_passes_text_and_json(capsys) -> None:
    assert main(["validate-registry", str(EXAMPLE_REGISTRY)]) == 0
    assert "[PASS]" in capsys.readouterr().out

    assert main(["validate-registry", str(EXAMPLE_REGISTRY), "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["passed"] is True
    assert payload["server_count"] == 3
    assert payload["findings"] == []


def test_validate_registry_violation_exits_1(tmp_path: Path, capsys) -> None:
    registry = {
        "version": 1,
        "servers": [
            {
                "name": "prod-db-writer",
                "owner": "data-team",
                "status": "pending",
                "data_class": 4,
                "tools": [{"name": "update_rows", "permission_level": 3}],
            }
        ],
    }
    path = _write_json(tmp_path / "registry.json", registry)

    assert main(["validate-registry", str(path)]) == 1
    out = capsys.readouterr().out
    assert "[FAIL]" in out
    assert "UNAPPROVED_SERVER" in out
    assert "MISSING_APPROVER" in out
    assert "DATA_CLASS_4_WRITE_FORBIDDEN" in out

    assert main(["validate-registry", str(path), "--format", "json"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["passed"] is False
    assert {f["code"] for f in payload["findings"]} == {
        "UNAPPROVED_SERVER",
        "MISSING_APPROVER",
        "DATA_CLASS_4_WRITE_FORBIDDEN",
    }


def test_validate_registry_file_errors_exit_1(tmp_path: Path, capsys) -> None:
    assert main(["validate-registry", str(tmp_path / "nope.json")]) == 1
    assert "Error validating registry" in capsys.readouterr().err

    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    assert main(["validate-registry", str(bad)]) == 1
    assert "Error validating registry" in capsys.readouterr().err


def test_score_checklist_template_passes_text_and_json(capsys) -> None:
    assert main(["score-checklist", str(TEMPLATE_CHECKLIST)]) == 0
    out = capsys.readouterr().out
    assert "[PASS]" in out
    assert "ai-basic-act-art31" in out
    assert "incident-response" in out

    assert main(["score-checklist", str(TEMPLATE_CHECKLIST), "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["passed"] is True
    assert len(payload["areas"]) == 7
    assert payload["missing_required"] == []
    assert 0.0 < payload["overall_percent"] < 100.0


def test_score_checklist_unmet_required_exits_1(tmp_path: Path, capsys) -> None:
    checklist = {
        "version": 1,
        "areas": [
            {
                "id": "area-a",
                "title": "Area A",
                "items": [
                    {"id": "i1", "title": "must do", "required": True, "status": "partial"},
                    {"id": "i2", "title": "done item", "required": True, "status": "done"},
                ],
            }
        ],
    }
    path = _write_json(tmp_path / "checklist.json", checklist)

    assert main(["score-checklist", str(path)]) == 1
    out = capsys.readouterr().out
    assert "[FAIL]" in out
    assert "overall=75.0%" in out
    assert "i1" in out

    assert main(["score-checklist", str(path), "--format", "json"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["passed"] is False
    assert payload["missing_required"][0]["item_id"] == "i1"


def test_score_checklist_file_errors_exit_1(tmp_path: Path, capsys) -> None:
    assert main(["score-checklist", str(tmp_path / "nope.json")]) == 1
    assert "Error scoring checklist" in capsys.readouterr().err

    bad = _write_json(tmp_path / "bad.json", {"version": 1, "areas": []})
    assert main(["score-checklist", str(bad)]) == 1
    assert "Error scoring checklist" in capsys.readouterr().err


def test_metadata_example_distinguishes_general_and_deepfake() -> None:
    doc = json.loads(METADATA_EXAMPLE.read_text(encoding="utf-8"))
    classes = {e["content_class"] for e in doc["examples"]}
    assert classes == {"general_generated", "deepfake_synthetic"}
    for example in doc["examples"]:
        assert example["ai_generated"] is True
        assert example["label_text"]
        if example["content_class"] == "deepfake_synthetic":
            assert example["is_deepfake_or_synthetic_person"] is True
            assert example["synthetic_subject"]["consent_obtained"] is True
        else:
            assert example["is_deepfake_or_synthetic_person"] is False
