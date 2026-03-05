from databricks_workflow_reliability.quality import evaluate_quality_gates, quality_gate_passed


def test_quality_gate_pass_when_all_checks_above_threshold():
    checks = evaluate_quality_gates(
        metrics={"null_rate_check": 0.97, "freshness_check": 0.96},
        required_checks=["null_rate_check", "freshness_check"],
    )
    assert checks["null_rate_check"] is True
    assert checks["freshness_check"] is True
    assert quality_gate_passed(checks) is True


def test_quality_gate_fail_when_missing_metric():
    checks = evaluate_quality_gates(
        metrics={"null_rate_check": 0.97},
        required_checks=["null_rate_check", "freshness_check"],
    )
    assert checks["freshness_check"] is False
    assert quality_gate_passed(checks) is False
