# EngineeringWorkflow

Personal AI-assisted engineering operating protocol, approved v1.0 (2026-12-12).

Read [WORKFLOW.md](WORKFLOW.md) for the authoritative rules. [AGENTS.md](AGENTS.md) is the entry point for agents. The scripts use Python 3.9+ standard library only.

## Start a project

```sh
python tools/init_project.py ../HuaweiChallenge
cd ../HuaweiChallenge
```

For an existing project, use its path instead. Existing files are never overwritten; integrate any pre-existing AGENTS.md manually. The initializer copies the workflow, protocols, templates and tools into the target. Review PROJECT.md and ROADMAP.md and record owner approval before implementation. No remote repo, Git commits, dependency installs or agent sessions are created by the initializer.

## Record tasks and report

From the target project root:

```sh
python tools/task_tracker.py start T-001 --title 'Build baseline'
python tools/event_logger.py PROGRESS --task T-001 --message 'Parser implemented'
python tools/event_logger.py BENCHMARK --task T-001 --message 'Baseline measured' --data '{"runtime_ms":1200}'
python tools/task_tracker.py finish T-001 --result 'Compiled and executed sample successfully'
python tools/generate_report.py
python tools/generate_report.py --watch --interval 1800
```

The watch command prints an immediate report, emits important events observed while running, then prints a periodic report every 30 minutes. It runs in the foreground until stopped. Logs persist in `tracking/events.jsonl`, with reports under `tracking/reports/`. All times are UTC. To receive reports in Dot, connect a real runner or connector that can read these logs/terminal events; this repository alone cannot grant terminal access, launch Codex or send notifications. A stopped runner cannot report live; historical events remain available. The scripts record evidence provided by agents, not independently verified facts.

For public repositories, do not log secrets, personal data, confidential code, credentials or competition data that may not be shared. Decide which tracking artifacts can be committed; private/raw artifacts should stay local. See [protocols/reporting.md](protocols/reporting.md).

## Verify toolkit

```sh
python -m unittest discover -s tests -v
```

## Versioning

Minor clarifications and tooling fixes within the approved policy may be committed by agents with a changelog entry. Any change to goals, acceptance authority, resource policy or other major workflow behavior needs owner approval.
