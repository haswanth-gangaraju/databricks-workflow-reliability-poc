from databricks_workflow_reliability.models import TaskSpec
from databricks_workflow_reliability.pipeline import run_workflow


def test_retry_then_success_flow():
    calls = {}

    def executor(task_id: str, attempt: int):
        calls.setdefault(task_id, 0)
        calls[task_id] += 1
        if task_id == "transform" and attempt == 1:
            return False, "transient"
        return True, "ok"

    summary = run_workflow(
        workflow_name="retry-demo",
        tasks=[
            TaskSpec(task_id="ingest"),
            TaskSpec(task_id="transform", depends_on=["ingest"], max_retries=1),
        ],
        task_executor=executor,
    )

    assert summary.status == "success"
    assert summary.task_results["transform"].attempts == 2
    assert calls["transform"] == 2


def test_failed_dependency_skips_downstream():
    def executor(task_id: str, attempt: int):
        if task_id == "ingest":
            return False, "hard failure"
        return True, "ok"

    summary = run_workflow(
        workflow_name="blocked-demo",
        tasks=[
            TaskSpec(task_id="ingest", max_retries=0),
            TaskSpec(task_id="transform", depends_on=["ingest"]),
        ],
        task_executor=executor,
    )

    assert summary.status == "failed"
    assert summary.task_results["ingest"].status == "failed"
    assert summary.task_results["transform"].status == "skipped"
