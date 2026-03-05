from typing import Callable, Dict, Iterable

from .models import TaskRunResult, TaskSpec, WorkflowRunSummary
from .workflow import topological_order


TaskExecutor = Callable[[str, int], tuple[bool, str]]


def run_workflow(
    workflow_name: str,
    tasks: Iterable[TaskSpec],
    task_executor: TaskExecutor,
) -> WorkflowRunSummary:
    task_list = list(tasks)
    task_map = {task.task_id: task for task in task_list}
    ordered = topological_order(task_list)

    results: Dict[str, TaskRunResult] = {}
    blocked = set()

    for task_id in ordered:
        task = task_map[task_id]
        if any(dep in blocked for dep in task.depends_on):
            blocked.add(task_id)
            results[task_id] = TaskRunResult(
                task_id=task_id,
                attempts=0,
                status="skipped",
                details="Skipped due to failed dependency",
            )
            continue

        status = "failed"
        details = "Execution failed"
        attempts = 0
        for attempt in range(1, task.max_retries + 2):
            attempts = attempt
            ok, detail = task_executor(task_id, attempt)
            details = detail
            if ok:
                status = "success"
                break

        if status != "success":
            blocked.add(task_id)

        results[task_id] = TaskRunResult(
            task_id=task_id,
            attempts=attempts,
            status=status,
            details=details,
        )

    succeeded = sum(1 for r in results.values() if r.status == "success")
    failed = sum(1 for r in results.values() if r.status == "failed")
    skipped = sum(1 for r in results.values() if r.status == "skipped")
    workflow_status = "success" if failed == 0 else "failed"

    return WorkflowRunSummary(
        workflow_name=workflow_name,
        status=workflow_status,
        succeeded_tasks=succeeded,
        failed_tasks=failed,
        skipped_tasks=skipped,
        task_results=results,
    )

