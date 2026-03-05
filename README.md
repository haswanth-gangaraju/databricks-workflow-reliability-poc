# Databricks Workflow Reliability POC

Role-aligned POC for the Opus `Data Engineer` posting, focused on reliable Databricks-style pipeline orchestration.

## What This Demonstrates

- Dependency-aware task orchestration (DAG execution order)
- Retry behavior for transient failures
- Critical quality-gate checks before publish steps
- Run summary generation for operational observability

## Structure

- `src/databricks_workflow_reliability/workflow.py`: DAG order and dependency validation
- `src/databricks_workflow_reliability/pipeline.py`: execution engine with retries and skip-on-failure behavior
- `src/databricks_workflow_reliability/quality.py`: quality gate evaluation helpers
- `main.py`: demo run that writes `workflow_run_summary.json`
- `tests/`: unit tests for workflow ordering, retry logic, and quality gates

## Run

```bash
python main.py
```

## Test

```bash
set PYTHONPATH=src
pytest -q
```

