from collections import defaultdict, deque
from typing import Dict, Iterable, List

from .models import TaskSpec


def topological_order(tasks: Iterable[TaskSpec]) -> List[str]:
    task_map = {t.task_id: t for t in tasks}
    indegree = {tid: 0 for tid in task_map}
    children: Dict[str, List[str]] = defaultdict(list)

    for task in task_map.values():
        for dep in task.depends_on:
            if dep not in task_map:
                raise ValueError(f"Unknown dependency '{dep}' for task '{task.task_id}'")
            children[dep].append(task.task_id)
            indegree[task.task_id] += 1

    queue = deque([task_id for task_id, deg in indegree.items() if deg == 0])
    ordered = []
    while queue:
        current = queue.popleft()
        ordered.append(current)
        for child in children[current]:
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)

    if len(ordered) != len(task_map):
        raise ValueError("Cycle detected in workflow dependencies")

    return ordered

