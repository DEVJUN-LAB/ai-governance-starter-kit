"""Scoring for the seven-area AI governance checklist.

Input document shape::

    {
      "version": 1,
      "areas": [
        {
          "id": "ai-basic-act-art31",
          "title": "AI 기본법 제31조",
          "items": [
            {"id": "art31-notice-copy", "title": "...", "required": true,
             "status": "done"}
          ]
        }
      ]
    }

Item status values: ``done`` (full credit), ``partial`` (half credit),
``not_done`` (no credit), and ``not_applicable`` (excluded from the
denominator). A required item counts as unmet unless its status is ``done``;
``partial`` therefore still appears in the unmet-required list. An area (or
the whole checklist) with no applicable items scores 100.0 by convention, so
callers should also look at the applicable item counts.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

STATUS_CREDIT: dict[str, float] = {"done": 1.0, "partial": 0.5, "not_done": 0.0}
NOT_APPLICABLE = "not_applicable"
SUPPORTED_CHECKLIST_VERSION = 1


@dataclass(frozen=True)
class MissingRequiredItem:
    """A required checklist item that is not fully done."""

    area_id: str
    item_id: str
    title: str
    status: str


@dataclass(frozen=True)
class AreaScore:
    """Completion score for one checklist area."""

    area_id: str
    title: str
    applicable_count: int
    earned_credit: float
    percent: float
    missing_required: tuple[MissingRequiredItem, ...]


@dataclass(frozen=True)
class ChecklistReport:
    """Result of scoring a checklist document."""

    areas: tuple[AreaScore, ...]
    overall_percent: float
    missing_required: tuple[MissingRequiredItem, ...]

    @property
    def passed(self) -> bool:
        """True when no required item is unmet."""
        return not self.missing_required


def _percent(earned: float, applicable: int) -> float:
    if applicable == 0:
        return 100.0
    return round(earned / applicable * 100.0, 1)


def _require_str(obj: dict[str, Any], field: str, context: str) -> str:
    value = obj.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{context}: missing or empty required string field '{field}'")
    return value


def _score_area(area: Any, seen_area_ids: set[str]) -> AreaScore:
    if not isinstance(area, dict):
        raise ValueError("each checklist area must be a JSON object")
    area_id = _require_str(area, "id", "area")
    if area_id in seen_area_ids:
        raise ValueError(f"duplicate area id '{area_id}'")
    seen_area_ids.add(area_id)
    title = area.get("title")
    area_title = title if isinstance(title, str) and title.strip() else area_id

    items = area.get("items")
    if not isinstance(items, list):
        raise ValueError(f"area '{area_id}': 'items' must be a JSON array")

    applicable = 0
    earned = 0.0
    missing: list[MissingRequiredItem] = []
    seen_item_ids: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError(f"area '{area_id}': each item must be a JSON object")
        item_id = _require_str(item, "id", f"area '{area_id}' item")
        if item_id in seen_item_ids:
            raise ValueError(f"area '{area_id}': duplicate item id '{item_id}'")
        seen_item_ids.add(item_id)
        item_title = item.get("title")
        title_text = item_title if isinstance(item_title, str) and item_title.strip() else item_id
        required = item.get("required", False)
        if not isinstance(required, bool):
            raise ValueError(f"area '{area_id}' item '{item_id}': 'required' must be a boolean")
        status = item.get("status", "not_done")
        if status == NOT_APPLICABLE:
            continue
        if status not in STATUS_CREDIT:
            raise ValueError(
                f"area '{area_id}' item '{item_id}': status must be one of "
                f"{sorted(STATUS_CREDIT)} or '{NOT_APPLICABLE}', got {status!r}"
            )
        applicable += 1
        earned += STATUS_CREDIT[status]
        if required and status != "done":
            missing.append(
                MissingRequiredItem(
                    area_id=area_id, item_id=item_id, title=title_text, status=status
                )
            )

    return AreaScore(
        area_id=area_id,
        title=area_title,
        applicable_count=applicable,
        earned_credit=earned,
        percent=_percent(earned, applicable),
        missing_required=tuple(missing),
    )


def score_checklist(data: Any) -> ChecklistReport:
    """Score a parsed checklist document.

    Raises ValueError on structural problems (missing ids, duplicate ids,
    unknown status values, unsupported version).
    """
    if not isinstance(data, dict):
        raise ValueError("checklist root must be a JSON object")
    version = data.get("version", SUPPORTED_CHECKLIST_VERSION)
    if version != SUPPORTED_CHECKLIST_VERSION or isinstance(version, bool):
        raise ValueError(
            f"checklist version must be {SUPPORTED_CHECKLIST_VERSION}, got {version!r}"
        )
    areas = data.get("areas")
    if not isinstance(areas, list) or not areas:
        raise ValueError("checklist 'areas' must be a non-empty JSON array")

    seen_area_ids: set[str] = set()
    area_scores = tuple(_score_area(area, seen_area_ids) for area in areas)
    total_applicable = sum(a.applicable_count for a in area_scores)
    total_earned = sum(a.earned_credit for a in area_scores)
    missing = tuple(item for area in area_scores for item in area.missing_required)
    return ChecklistReport(
        areas=area_scores,
        overall_percent=_percent(total_earned, total_applicable),
        missing_required=missing,
    )


def load_checklist(path: Path) -> Any:
    """Load and parse a checklist JSON file. Raises OSError/JSONDecodeError."""
    return json.loads(path.read_text(encoding="utf-8"))


def score_checklist_file(path: Path) -> ChecklistReport:
    """Load a checklist JSON file from disk and score it."""
    return score_checklist(load_checklist(path))
