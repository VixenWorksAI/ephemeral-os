"""System compatibility and requirements verification tool for in-RAM hypervisor execution."""

from __future__ import annotations

from ephemeral_os.compatibility_checker import run_all_checks
from ephemeral_os.compatibility_report import CompatibilityReport, build_report, format_report
from ephemeral_os.system_info import collect_system_info


def build_compatibility_report() -> CompatibilityReport:
    system_info = collect_system_info()
    results = run_all_checks(system_info)
    return build_report(results)


def run_compatibility_tool() -> None:
    report = build_compatibility_report()
    print(format_report(report))


if __name__ == "__main__":
    run_compatibility_tool()
