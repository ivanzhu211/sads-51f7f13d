from __future__ import annotations

from collections import Counter

from app.schemas import LintIssue, LintReport, LintRequest


def lint_schema(payload: LintRequest) -> LintReport:
    issues: list[LintIssue] = []

    if not payload.description.strip():
        issues.append(
            LintIssue(
                severity="warning",
                code="missing_description",
                message="Description is missing.",
            )
        )

    if _looks_mixed_case(payload.name):
        issues.append(
            LintIssue(
                severity="warning",
                code="mixed_casing",
                message="Name mixes camelCase and snake_case patterns.",
            )
        )

    path = payload.fields.get("path")
    if isinstance(path, str) and path.count("{") != path.count("}"):
        issues.append(
            LintIssue(
                severity="error",
                code="unbalanced_path",
                message="Path placeholder braces are unbalanced.",
            )
        )

    field_names = list(payload.fields.get("properties", {}).keys())
    duplicates = [name for name, count in Counter(field_names).items() if count > 1]
    for name in duplicates:
        issues.append(
            LintIssue(
                severity="error",
                code="duplicate_field",
                message=f"Duplicate field name: {name}",
            )
        )

    if payload.kind == "graphql" and _has_self_reference(payload.fields):
        issues.append(
            LintIssue(
                severity="warning",
                code="circular_graphql_reference",
                message="GraphQL type appears to reference itself.",
            )
        )

    if not issues:
        issues.append(
            LintIssue(
                severity="info",
                code="clean",
                message="No obvious issues found.",
            )
        )

    return LintReport(issues=issues)


def _looks_mixed_case(value: str) -> bool:
    return "_" in value and any(char.isupper() for char in value)


def _has_self_reference(fields: dict) -> bool:
    ref = fields.get("ref")
    name = fields.get("name")
    return isinstance(ref, str) and isinstance(name, str) and ref == name

