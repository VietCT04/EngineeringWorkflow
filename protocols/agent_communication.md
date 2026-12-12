# Agent communication

Use a task contract: task ID, objective, relevant context, scope/non-goals, acceptance checks, dependencies and resource limits. Agent can design solution unless manager specifies details. Parallel work only on independent tasks; coordinate shared interfaces.

Emit one line per event using tools/event_logger.py: `[TYPE] {JSON}`. JSON contains timestamp, type, task, message and data. Core types: TASK_START, PROGRESS, BUILD, RUN, BENCHMARK, RESULT, BLOCKER, REGRESSION, ABANDONED, COMMIT, TASK_DONE, MILESTONE, DECISION. Important events must be emitted promptly; persistent JSONL is the fallback when a terminal disconnects. Blocker message should include reason, immediate action and what can proceed. Do not claim Dot sees logs unless the real integration has been tested. Do not leak secrets or private artifacts into public logs.
