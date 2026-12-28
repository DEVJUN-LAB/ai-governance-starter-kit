# Changelog

All notable changes to `ai-governance-starter-kit` are documented in this file.

## [0.1.0] - 2026-12-28

### Added
- AI Basic Act Article 31 templates (`templates/ai-basic-act-art31/`): advance-notice copy for terms/onboarding/UI banners, generated-content metadata JSON example distinguishing general generated content from deepfake/synthetic content, and a deepfake labeling checklist. Templates state they are not legal advice and carry a 2026-12-28 baseline date.
- MCP server approval registry (`templates/mcp-registry/` + `registry.py`): JSON Schema, a passing sample registry, and validation of approval status, approver presence, and tool permission level (1-5) against data class (1-4) policy.
- Shadow AI templates (`templates/shadow-ai/`): inventory survey (Markdown/CSV) for 20-200 person organizations and a per-data-class policy template.
- Seven-area governance checklist (`templates/checklist-v1/` + `checklist.py`): Markdown and JSON checklist with per-area completion scoring; `not_applicable` items are excluded from the denominator.
- Zero-dependency `ai-gov` CLI (`validate-registry`, `score-checklist`, both with `--format text|json`) and strict `mypy --strict` + `ruff` + `pytest-cov` CI workflow.
