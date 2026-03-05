from typing import Dict, Iterable


def evaluate_quality_gates(metrics: Dict[str, float], required_checks: Iterable[str]) -> Dict[str, bool]:
    """
    Evaluate minimal quality checks used as hard gates before publish tasks.
    """
    checks = {}
    for check in required_checks:
        value = metrics.get(check)
        checks[check] = bool(value is not None and value >= 0.95)
    return checks


def quality_gate_passed(checks: Dict[str, bool]) -> bool:
    return all(checks.values()) if checks else True

