"""Validation for the internal MCP server approval registry.

The registry is a JSON document listing every MCP server an organization has
approved for internal use, who owns and approved it, the highest data class it
may touch, and the permission level of each tool it exposes.

Permission levels (tool capability):
    1 read, 2 create, 3 modify, 4 external transfer, 5 admin.

Data classes (sensitivity of the data a server can reach):
    1 public, 2 internal general, 3 source code / design documents,
    4 personal data / production databases.

Policy enforced here:
    - Every listed server must have ``status == "approved"`` and a named
      ``approver``; anything else is treated as an unapproved server.
    - Data class 4 allows read/create tools only (permission level <= 2);
      modify, external transfer, and admin tools are violations.
    - Data class 3 forbids external transfer and admin tools
      (permission level <= 3).
    - Permission levels must be within 1-5 and data classes within 1-4.
    - Required fields must be present and correctly typed, and server/tool
      names must not repeat within their scope.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeGuard

PERMISSION_LEVELS: dict[int, str] = {
    1: "read",
    2: "create",
    3: "modify",
    4: "external_transfer",
    5: "admin",
}

DATA_CLASSES: dict[int, str] = {
    1: "public",
    2: "internal_general",
    3: "source_code_design",
    4: "personal_data_production_db",
}

# Highest tool permission level allowed per data class.
MAX_PERMISSION_BY_DATA_CLASS: dict[int, int] = {1: 5, 2: 5, 3: 3, 4: 2}

SUPPORTED_REGISTRY_VERSION = 1


@dataclass(frozen=True)
class RegistryFinding:
    """One policy violation found in a registry document."""

    code: str
    server: str
    message: str
    tool: str | None = None


@dataclass(frozen=True)
class RegistryReport:
    """Result of validating a registry document."""

    findings: tuple[RegistryFinding, ...]
    server_count: int

    @property
    def passed(self) -> bool:
        return not self.findings


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _non_empty_str(value: Any) -> TypeGuard[str]:
    return isinstance(value, str) and bool(value.strip())


def _validate_tool(
    tool: Any,
    server_name: str,
    data_class: int | None,
    seen_tools: set[str],
    findings: list[RegistryFinding],
) -> None:
    if not isinstance(tool, dict):
        findings.append(
            RegistryFinding("INVALID_TYPE", server_name, "tool entry must be a JSON object")
        )
        return
    name = tool.get("name")
    tool_name = name if _non_empty_str(name) else "<unnamed>"
    if not _non_empty_str(name):
        findings.append(
            RegistryFinding(
                "MISSING_FIELD", server_name, "tool is missing required field 'name'", tool_name
            )
        )
    elif name in seen_tools:
        findings.append(
            RegistryFinding(
                "DUPLICATE_TOOL", server_name, f"duplicate tool name '{name}'", tool_name
            )
        )
    else:
        seen_tools.add(name)

    level = tool.get("permission_level")
    if level is None:
        findings.append(
            RegistryFinding(
                "MISSING_FIELD",
                server_name,
                "tool is missing required field 'permission_level'",
                tool_name,
            )
        )
        return
    if not _is_int(level) or level not in PERMISSION_LEVELS:
        findings.append(
            RegistryFinding(
                "INVALID_PERMISSION_LEVEL",
                server_name,
                f"permission_level must be an integer in 1-5, got {level!r}",
                tool_name,
            )
        )
        return
    if data_class is None:
        return
    max_level = MAX_PERMISSION_BY_DATA_CLASS[data_class]
    if level > max_level:
        code = (
            "DATA_CLASS_4_WRITE_FORBIDDEN" if data_class == 4 else "DATA_CLASS_3_EXTERNAL_FORBIDDEN"
        )
        findings.append(
            RegistryFinding(
                code,
                server_name,
                f"data class {data_class} ({DATA_CLASSES[data_class]}) allows permission "
                f"level <= {max_level}, but tool has level {level} "
                f"({PERMISSION_LEVELS[level]})",
                tool_name,
            )
        )


def _validate_server(
    server: Any, seen_servers: set[str], findings: list[RegistryFinding]
) -> None:
    if not isinstance(server, dict):
        findings.append(
            RegistryFinding("INVALID_TYPE", "<unknown>", "server entry must be a JSON object")
        )
        return
    name = server.get("name")
    server_name = name if _non_empty_str(name) else "<unnamed>"
    if not _non_empty_str(name):
        findings.append(
            RegistryFinding("MISSING_FIELD", server_name, "server is missing required field 'name'")
        )
    elif name in seen_servers:
        findings.append(
            RegistryFinding("DUPLICATE_SERVER", server_name, f"duplicate server name '{name}'")
        )
    else:
        seen_servers.add(name)

    if not _non_empty_str(server.get("owner")):
        findings.append(
            RegistryFinding(
                "MISSING_FIELD", server_name, "server is missing required field 'owner'"
            )
        )

    status = server.get("status")
    if status is None:
        findings.append(
            RegistryFinding(
                "MISSING_FIELD", server_name, "server is missing required field 'status'"
            )
        )
    elif status != "approved":
        findings.append(
            RegistryFinding(
                "UNAPPROVED_SERVER",
                server_name,
                f"server status is {status!r}, not 'approved'; unapproved servers "
                "must not be listed as available for use",
            )
        )

    if not _non_empty_str(server.get("approver")):
        findings.append(
            RegistryFinding(
                "MISSING_APPROVER",
                server_name,
                "server has no approver; every approved server needs a named approver",
            )
        )

    raw_data_class = server.get("data_class")
    data_class: int | None = None
    if raw_data_class is None:
        findings.append(
            RegistryFinding(
                "MISSING_FIELD", server_name, "server is missing required field 'data_class'"
            )
        )
    elif not _is_int(raw_data_class) or raw_data_class not in DATA_CLASSES:
        findings.append(
            RegistryFinding(
                "INVALID_DATA_CLASS",
                server_name,
                f"data_class must be an integer in 1-4, got {raw_data_class!r}",
            )
        )
    else:
        data_class = raw_data_class

    tools = server.get("tools")
    if tools is None:
        findings.append(
            RegistryFinding(
                "MISSING_FIELD", server_name, "server is missing required field 'tools'"
            )
        )
        return
    if not isinstance(tools, list):
        findings.append(
            RegistryFinding("INVALID_TYPE", server_name, "'tools' must be a JSON array")
        )
        return
    seen_tools: set[str] = set()
    for tool in tools:
        _validate_tool(tool, server_name, data_class, seen_tools, findings)


def validate_registry(data: Any) -> RegistryReport:
    """Validate a parsed registry document and return structured findings."""
    findings: list[RegistryFinding] = []
    if not isinstance(data, dict):
        findings.append(
            RegistryFinding("INVALID_TYPE", "<registry>", "registry root must be a JSON object")
        )
        return RegistryReport(findings=tuple(findings), server_count=0)

    version = data.get("version")
    if version is None:
        findings.append(
            RegistryFinding("MISSING_FIELD", "<registry>", "registry is missing field 'version'")
        )
    elif not _is_int(version) or version != SUPPORTED_REGISTRY_VERSION:
        findings.append(
            RegistryFinding(
                "UNSUPPORTED_VERSION",
                "<registry>",
                f"registry version must be {SUPPORTED_REGISTRY_VERSION}, got {version!r}",
            )
        )

    servers = data.get("servers")
    if servers is None:
        findings.append(
            RegistryFinding("MISSING_FIELD", "<registry>", "registry is missing field 'servers'")
        )
        return RegistryReport(findings=tuple(findings), server_count=0)
    if not isinstance(servers, list):
        findings.append(
            RegistryFinding("INVALID_TYPE", "<registry>", "'servers' must be a JSON array")
        )
        return RegistryReport(findings=tuple(findings), server_count=0)

    seen_servers: set[str] = set()
    for server in servers:
        _validate_server(server, seen_servers, findings)
    return RegistryReport(findings=tuple(findings), server_count=len(servers))


def load_registry(path: Path) -> Any:
    """Load and parse a registry JSON file. Raises OSError/JSONDecodeError."""
    return json.loads(path.read_text(encoding="utf-8"))


def validate_registry_file(path: Path) -> RegistryReport:
    """Load a registry JSON file from disk and validate it."""
    return validate_registry(load_registry(path))
