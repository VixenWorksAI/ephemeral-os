"""Unit tests for compatibility report building and formatting."""

from __future__ import annotations

from ephemeral_os.compatibility_checker import CheckResult, CheckStatus
from ephemeral_os.compatibility_report import (
    CompatibilityReport,
    _derive_overall_status,
    build_report,
    format_report,
)


def _pass_result(name: str = "Test Check") -> CheckResult:
    return CheckResult(name=name, status=CheckStatus.PASS, message="All good")


def _warn_result(name: str = "Test Check") -> CheckResult:
    return CheckResult(name=name, status=CheckStatus.WARN, message="Marginal", suggestion="Improve this")


def _fail_result(name: str = "Test Check") -> CheckResult:
    return CheckResult(name=name, status=CheckStatus.FAIL, message="Critical failure", suggestion="Fix this")


# ── Overall status derivation ─────────────────────────────────────────────────


def test_derive_overall_status_is_pass_when_all_pass() -> None:
    results = [_pass_result("A"), _pass_result("B"), _pass_result("C")]
    assert _derive_overall_status(results) == CheckStatus.PASS


def test_derive_overall_status_is_warn_when_any_warn() -> None:
    results = [_pass_result("A"), _warn_result("B"), _pass_result("C")]
    assert _derive_overall_status(results) == CheckStatus.WARN


def test_derive_overall_status_is_fail_when_any_fail() -> None:
    results = [_pass_result("A"), _warn_result("B"), _fail_result("C")]
    assert _derive_overall_status(results) == CheckStatus.FAIL


def test_derive_overall_status_fail_takes_precedence_over_warn() -> None:
    results = [_fail_result("A"), _warn_result("B")]
    assert _derive_overall_status(results) == CheckStatus.FAIL


# ── build_report ──────────────────────────────────────────────────────────────


def test_build_report_returns_compatibility_report() -> None:
    results = [_pass_result()]
    report = build_report(results)
    assert isinstance(report, CompatibilityReport)


def test_build_report_stores_results_as_tuple() -> None:
    results = [_pass_result("A"), _warn_result("B")]
    report = build_report(results)
    assert isinstance(report.results, tuple)
    assert len(report.results) == 2


def test_build_report_derives_pass_overall_status() -> None:
    report = build_report([_pass_result()])
    assert report.overall_status == CheckStatus.PASS


def test_build_report_derives_warn_overall_status() -> None:
    report = build_report([_pass_result(), _warn_result()])
    assert report.overall_status == CheckStatus.WARN


def test_build_report_derives_fail_overall_status() -> None:
    report = build_report([_fail_result()])
    assert report.overall_status == CheckStatus.FAIL


def test_build_report_is_frozen() -> None:
    report = build_report([_pass_result()])
    try:
        report.overall_status = CheckStatus.FAIL  # type: ignore[misc]
        assert False, "Expected FrozenInstanceError"
    except Exception:
        pass


# ── format_report ─────────────────────────────────────────────────────────────


def test_format_report_returns_string() -> None:
    report = build_report([_pass_result()])
    assert isinstance(format_report(report), str)


def test_format_report_includes_check_message() -> None:
    result = CheckResult(name="RAM", status=CheckStatus.PASS, message="RAM is sufficient")
    report = build_report([result])
    output = format_report(report)
    assert "RAM is sufficient" in output


def test_format_report_includes_suggestion_when_present() -> None:
    result = _warn_result()
    report = build_report([result])
    output = format_report(report)
    assert "Improve this" in output


def test_format_report_omits_suggestion_arrow_when_absent() -> None:
    result = _pass_result()
    report = build_report([result])
    output = format_report(report)
    assert "→" not in output


def test_format_report_includes_pass_icon() -> None:
    report = build_report([_pass_result()])
    output = format_report(report)
    assert "✓" in output


def test_format_report_includes_warn_icon() -> None:
    report = build_report([_warn_result()])
    output = format_report(report)
    assert "⚠" in output


def test_format_report_includes_fail_icon() -> None:
    report = build_report([_fail_result()])
    output = format_report(report)
    assert "✗" in output


def test_format_report_includes_overall_ready_label_for_pass() -> None:
    report = build_report([_pass_result()])
    output = format_report(report)
    assert "READY" in output


def test_format_report_includes_not_compatible_label_for_fail() -> None:
    report = build_report([_fail_result()])
    output = format_report(report)
    assert "NOT COMPATIBLE" in output


def test_format_report_includes_title() -> None:
    report = build_report([_pass_result()])
    output = format_report(report)
    assert "System Compatibility Report" in output
