"""AI governance starter kit: registry validation and checklist scoring.

Templates under ``templates/`` cover AI Basic Act Article 31 notices, the MCP
server approval registry, shadow AI inventory/policy, and a seven-area
governance checklist. The Python package validates the registry and scores
the checklist using only the Python 3.11+ standard library.
"""

from ai_governance_kit.checklist import (
    AreaScore,
    ChecklistReport,
    MissingRequiredItem,
    load_checklist,
    score_checklist,
    score_checklist_file,
)
from ai_governance_kit.registry import (
    DATA_CLASSES,
    MAX_PERMISSION_BY_DATA_CLASS,
    PERMISSION_LEVELS,
    RegistryFinding,
    RegistryReport,
    load_registry,
    validate_registry,
    validate_registry_file,
)

__version__ = "0.1.0"

__all__ = [
    "DATA_CLASSES",
    "MAX_PERMISSION_BY_DATA_CLASS",
    "PERMISSION_LEVELS",
    "AreaScore",
    "ChecklistReport",
    "MissingRequiredItem",
    "RegistryFinding",
    "RegistryReport",
    "__version__",
    "load_checklist",
    "load_registry",
    "score_checklist",
    "score_checklist_file",
    "validate_registry",
    "validate_registry_file",
]
