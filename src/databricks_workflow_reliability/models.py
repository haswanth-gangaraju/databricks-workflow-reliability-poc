from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class TaskSpec:
    task_id: str
    depends_on: List[str] = field(default_factory=list)
    max_retries: int = 1
    critical_quality_gate: bool = False


@dataclass
class TaskRunResult:
    task_id: str
    attempts: int
    status: str
    details: str


@dataclass
class WorkflowRunSummary:
    workflow_name: str
    status: str
    succeeded_tasks: int
    failed_tasks: int
    skipped_tasks: int
    task_results: Dict[str, TaskRunResult]
