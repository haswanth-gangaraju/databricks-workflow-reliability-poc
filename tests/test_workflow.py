import pytest

from databricks_workflow_reliability.models import TaskSpec
from databricks_workflow_reliability.workflow import topological_order


def test_topological_order_respects_dependencies():
    tasks = [
        TaskSpec(task_id="a"),
        TaskSpec(task_id="b", depends_on=["a"]),
        TaskSpec(task_id="c", depends_on=["b"]),
    ]
    ordered = topological_order(tasks)
    assert ordered.index("a") < ordered.index("b") < ordered.index("c")


def test_topological_order_detects_cycle():
    tasks = [
        TaskSpec(task_id="a", depends_on=["b"]),
        TaskSpec(task_id="b", depends_on=["a"]),
    ]
    with pytest.raises(ValueError):
        topological_order(tasks)
