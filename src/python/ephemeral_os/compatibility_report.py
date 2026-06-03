"""Compatibility report building and terminal output formatting."""

from __future__ import annotations

from dataclasses import dataclass

from ephemeral_os.compatibility_checker import CheckResult, CheckStatus

_STATUS_ICON: dict[CheckStatus, str] = {
    CheckStatus.PASS: "✓",
    CheckStatus.WARN: "⚠",
    CheckStatus.FAIL: "✗",
}

_OVERALL_LABEL: dict[CheckStatus, str] = {
    CheckStatus.PASS: "READY — system meets all in-RAM execution requirements",
    CheckStatus.WARN: "READY WITH WARNINGS — review suggestions before executing",
    CheckStatus.FAIL: "NOT COMPATIBLE — system does not meet minimum requirements",
}


@dataclass(frozen=True)
class CompatibilityReport:
    results: tuple[CheckResult, ...]
    overall_status: CheckStatus


def _derive_overall_status(results: list[CheckResult]) -> CheckStatus:
    statuses = {r.status for r in results}
    if CheckStatus.FAIL in statuses:
        return CheckStatus.FAIL
    if CheckStatus.WARN in statuses:
        return CheckStatus.WARN
    return CheckStatus.PASS


def build_report(results: list[CheckResult]) -> CompatibilityReport:
    return CompatibilityReport(
        results=tuple(results),
        overall_status=_derive_overall_status(results),
    )


def _format_check_result(result: CheckResult) -> str:
    icon = _STATUS_ICON[result.status]
    lines = [f"  {icon} [{result.status.value.upper()}] {result.name}: {result.message}"]
    if result.suggestion:
        lines.append(f"      → {result.suggestion}")
    return "\n".join(lines)


def format_report(report: CompatibilityReport) -> str:
    title = "System Compatibility Report"
    rule = "─" * 50
    check_blocks = "\n".join(_format_check_result(r) for r in report.results)
    overall_label = _OVERALL_LABEL[report.overall_status]
    return f"{title}\n{rule}\n\n{check_blocks}\n\n{rule}\nOverall: {overall_label}"
