"""Tests for MCP approval registry validation."""

import copy
import json
from pathlib import Path
from typing import Any

from ai_governance_kit.registry import validate_registry, validate_registry_file

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = REPO_ROOT / "templates" / "mcp-registry" / "mcp-registry.example.json"
SCHEMA = REPO_ROOT / "templates" / "mcp-registry" / "mcp-registry.schema.json"


def _valid_registry() -> dict[str, Any]:
    return {
        "version": 1,
        "servers": [
            {
                "name": "docs-search",
                "owner": "platform-team",
                "approver": "security-lead",
                "status": "approved",
                "data_class": 2,
                "tools": [{"name": "search_docs", "permission_level": 1}],
            }
        ],
    }


def _codes(registry: Any) -> set[str]:
    return {f.code for f in validate_registry(registry).findings}


def test_shipped_example_registry_passes() -> None:
    report = validate_registry_file(EXAMPLE)
    assert report.passed
    assert report.server_count == 3
    assert report.findings == ()


def test_schema_and_example_agree_on_required_fields() -> None:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    example = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    assert set(schema["required"]) <= set(example)
    server_required = set(schema["$defs"]["server"]["required"])
    tool_required = set(schema["$defs"]["tool"]["required"])
    for server in example["servers"]:
        assert server_required <= set(server)
        for tool in server["tools"]:
            assert tool_required <= set(tool)


def test_valid_registry_passes() -> None:
    report = validate_registry(_valid_registry())
    assert report.passed
    assert report.server_count == 1


def test_unapproved_server_is_violation() -> None:
    registry = _valid_registry()
    registry["servers"][0]["status"] = "pending"
    report = validate_registry(registry)
    assert not report.passed
    assert "UNAPPROVED_SERVER" in _codes(registry)
    finding = report.findings[0]
    assert finding.server == "docs-search"
    assert "pending" in finding.message


def test_missing_approver_is_violation() -> None:
    registry = _valid_registry()
    del registry["servers"][0]["approver"]
    assert "MISSING_APPROVER" in _codes(registry)

    registry = _valid_registry()
    registry["servers"][0]["approver"] = "  "
    assert "MISSING_APPROVER" in _codes(registry)


def test_data_class_4_forbids_modify_and_above() -> None:
    for level in (3, 4, 5):
        registry = _valid_registry()
        registry["servers"][0]["data_class"] = 4
        registry["servers"][0]["tools"] = [{"name": "write", "permission_level": level}]
        assert "DATA_CLASS_4_WRITE_FORBIDDEN" in _codes(registry), level
    for level in (1, 2):
        registry = _valid_registry()
        registry["servers"][0]["data_class"] = 4
        registry["servers"][0]["tools"] = [{"name": "read", "permission_level": level}]
        assert validate_registry(registry).passed, level


def test_data_class_3_forbids_external_transfer_and_admin() -> None:
    for level in (4, 5):
        registry = _valid_registry()
        registry["servers"][0]["data_class"] = 3
        registry["servers"][0]["tools"] = [{"name": "send", "permission_level": level}]
        assert "DATA_CLASS_3_EXTERNAL_FORBIDDEN" in _codes(registry), level
    registry = _valid_registry()
    registry["servers"][0]["data_class"] = 3
    registry["servers"][0]["tools"] = [{"name": "edit", "permission_level": 3}]
    assert validate_registry(registry).passed


def test_out_of_range_levels_are_violations() -> None:
    registry = _valid_registry()
    registry["servers"][0]["data_class"] = 5
    assert "INVALID_DATA_CLASS" in _codes(registry)

    registry = _valid_registry()
    registry["servers"][0]["tools"][0]["permission_level"] = 6
    assert "INVALID_PERMISSION_LEVEL" in _codes(registry)

    registry = _valid_registry()
    registry["servers"][0]["tools"][0]["permission_level"] = 0
    assert "INVALID_PERMISSION_LEVEL" in _codes(registry)

    registry = _valid_registry()
    registry["servers"][0]["tools"][0]["permission_level"] = True
    assert "INVALID_PERMISSION_LEVEL" in _codes(registry)


def test_missing_required_fields_are_violations() -> None:
    for field in ("name", "owner", "status", "data_class", "tools"):
        registry = _valid_registry()
        del registry["servers"][0][field]
        assert "MISSING_FIELD" in _codes(registry), field

    registry = _valid_registry()
    del registry["servers"][0]["tools"][0]["permission_level"]
    assert "MISSING_FIELD" in _codes(registry)

    assert "MISSING_FIELD" in _codes({"servers": []})
    assert "MISSING_FIELD" in _codes({"version": 1})


def test_structural_problems_are_violations() -> None:
    assert "INVALID_TYPE" in _codes([1, 2, 3])
    assert "INVALID_TYPE" in _codes({"version": 1, "servers": "nope"})
    assert "UNSUPPORTED_VERSION" in _codes({"version": 2, "servers": []})

    registry = _valid_registry()
    registry["servers"].append(copy.deepcopy(registry["servers"][0]))
    assert "DUPLICATE_SERVER" in _codes(registry)

    registry = _valid_registry()
    registry["servers"][0]["tools"].append({"name": "search_docs", "permission_level": 1})
    assert "DUPLICATE_TOOL" in _codes(registry)
