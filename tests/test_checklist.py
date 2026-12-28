"""Tests for governance checklist scoring."""

import json
from pathlib import Path
from typing import Any

import pytest

from ai_governance_kit.checklist import score_checklist, score_checklist_file

REPO_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_JSON = REPO_ROOT / "templates" / "checklist-v1" / "checklist.json"
TEMPLATE_MD = REPO_ROOT / "templates" / "checklist-v1" / "checklist.md"

EXPECTED_AREA_IDS = [
    "ai-basic-act-art31",
    "shadow-ai-inventory",
    "vendor-privacy",
    "mcp-agent-permissions",
    "data-classification",
    "operations-logging",
    "incident-response",
]


def _checklist(items: list[dict[str, Any]]) -> dict[str, Any]:
    return {"version": 1, "areas": [{"id": "area-a", "title": "Area A", "items": items}]}


def test_shipped_template_scores_and_passes() -> None:
    report = score_checklist_file(TEMPLATE_JSON)
    assert [a.area_id for a in report.areas] == EXPECTED_AREA_IDS
    assert report.passed
    assert report.missing_required == ()
    assert 0.0 < report.overall_percent < 100.0


def test_template_markdown_matches_json_items() -> None:
    doc = json.loads(TEMPLATE_JSON.read_text(encoding="utf-8"))
    md = TEMPLATE_MD.read_text(encoding="utf-8")
    for area in doc["areas"]:
        assert area["id"] in md
        for item in area["items"]:
            assert item["id"] in md
            assert item["title"] in md


def test_scoring_weights_and_not_applicable_exclusion() -> None:
    report = score_checklist(
        _checklist(
            [
                {"id": "i1", "title": "done", "required": True, "status": "done"},
                {"id": "i2", "title": "partial", "required": False, "status": "partial"},
                {"id": "i3", "title": "todo", "required": False, "status": "not_done"},
                {"id": "i4", "title": "na", "required": True, "status": "not_applicable"},
            ]
        )
    )
    area = report.areas[0]
    assert area.applicable_count == 3
    assert area.percent == 50.0  # (1.0 + 0.5 + 0.0) / 3
    assert report.overall_percent == 50.0
    assert report.passed  # not_applicable required item is not unmet


def test_unmet_required_items_include_partial() -> None:
    report = score_checklist(
        _checklist(
            [
                {"id": "i1", "title": "half", "required": True, "status": "partial"},
                {"id": "i2", "title": "todo", "required": True, "status": "not_done"},
                {"id": "i3", "title": "opt", "required": False, "status": "not_done"},
            ]
        )
    )
    assert not report.passed
    assert [m.item_id for m in report.missing_required] == ["i1", "i2"]
    assert report.missing_required[0].status == "partial"
    assert report.missing_required[0].area_id == "area-a"


def test_missing_status_defaults_to_not_done() -> None:
    report = score_checklist(_checklist([{"id": "i1", "title": "x", "required": True}]))
    assert report.overall_percent == 0.0
    assert [m.item_id for m in report.missing_required] == ["i1"]


def test_all_not_applicable_scores_100_by_convention() -> None:
    report = score_checklist(
        _checklist([{"id": "i1", "title": "x", "required": True, "status": "not_applicable"}])
    )
    assert report.areas[0].applicable_count == 0
    assert report.overall_percent == 100.0
    assert report.passed


def test_structural_problems_raise_value_error() -> None:
    with pytest.raises(ValueError):
        score_checklist([1, 2])
    with pytest.raises(ValueError):
        score_checklist({"version": 2, "areas": [{"id": "a", "items": []}]})
    with pytest.raises(ValueError):
        score_checklist({"version": 1, "areas": []})
    with pytest.raises(ValueError):
        score_checklist(_checklist([{"title": "no id", "status": "done"}]))
    with pytest.raises(ValueError):
        score_checklist(_checklist([{"id": "i1", "status": "unknown-status"}]))
    with pytest.raises(ValueError):
        score_checklist(
            _checklist(
                [
                    {"id": "i1", "status": "done"},
                    {"id": "i1", "status": "done"},
                ]
            )
        )
    with pytest.raises(ValueError):
        score_checklist(
            {
                "version": 1,
                "areas": [
                    {"id": "a", "items": []},
                    {"id": "a", "items": []},
                ],
            }
        )
