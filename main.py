import json
from pathlib import Path

from databricks_workflow_reliability.models import TaskSpec
from databricks_workflow_reliability.pipeline import run_workflow
from databricks_workflow_reliability.quality import evaluate_quality_gates, quality_gate_passed


def demo_executor(task_id: str, attempt: int) -> tuple[bool, str]:
    if task_id == "silver_transform" and attempt == 1:
        return False, "Spark cluster transient timeout; retrying"
    if task_id == "gold_publish":
        checks = evaluate_quality_gates(
            metrics={"null_rate_check": 0.99, "freshness_check": 0.98},
            required_checks=["null_rate_check", "freshness_check"],
        )
        if not quality_gate_passed(checks):
            return False, f"Quality gate failed: {checks}"
    return True, "Task completed"


def build_default_workflow() -> list[TaskSpec]:
    return [
        TaskSpec(task_id="bronze_ingest", max_retries=1),
        TaskSpec(task_id="silver_transform", depends_on=["bronze_ingest"], max_retries=2),
        TaskSpec(task_id="quality_gate", depends_on=["silver_transform"], max_retries=0, critical_quality_gate=True),
        TaskSpec(task_id="gold_publish", depends_on=["quality_gate"], max_retries=1),
    ]


def write_summary(summary_path: Path) -> None:
    summary = run_workflow(
        workflow_name="databricks_reliability_demo",
        tasks=build_default_workflow(),
        task_executor=demo_executor,
    )
    payload = {
        "workflow_name": summary.workflow_name,
        "status": summary.status,
        "succeeded_tasks": summary.succeeded_tasks,
        "failed_tasks": summary.failed_tasks,
        "skipped_tasks": summary.skipped_tasks,
        "task_results": {
            task_id: {
                "attempts": result.attempts,
                "status": result.status,
                "details": result.details,
            }
            for task_id, result in summary.task_results.items()
        },
    }
    summary_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote workflow summary to {summary_path}")


if __name__ == "__main__":
    output = Path("workflow_run_summary.json")
    write_summary(output)
