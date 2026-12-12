"""Record task lifecycle events and reconstruct task status from the ledger."""
import argparse
import json
from event_logger import emit, read_events, ROOT


def tasks_from(events):
    tasks = {}
    for e in events:
        task = e.get("task")
        if not task:
            continue
        kind, timestamp, data = e["type"], e["timestamp"], e["data"]
        if kind not in {"TASK_START", "TASK_DONE", "TASK_FAILED", "BLOCKER", "TASK_RESUME"}:
            continue
        t = tasks.setdefault(task, {"id": task, "title": task, "status": "unknown",
                                    "started_at": None, "ended_at": None, "result": None,
                                    "commit": None, "evidence": None, "blocker": None})
        if kind == "TASK_START":
            t.update(title=data.get("title", e["message"]), status="running", started_at=timestamp,
                     ended_at=None, result=None, commit=None, evidence=None, blocker=None)
        elif kind == "BLOCKER":
            t.update(status="blocked", blocker=e["message"])
        elif kind == "TASK_RESUME":
            t.update(status="running", blocker=None, ended_at=None)
        else:
            t.update(status="done" if kind == "TASK_DONE" else "failed", ended_at=timestamp,
                     result=e["message"], commit=data.get("commit"), evidence=data.get("evidence"), blocker=None)
    return tasks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    start = sub.add_parser("start")
    start.add_argument("task")
    start.add_argument("--title", required=True)
    for action in ("block", "resume", "fail"):
        p = sub.add_parser(action)
        p.add_argument("task")
        p.add_argument("--reason", required=True)
    finish = sub.add_parser("finish")
    finish.add_argument("task")
    finish.add_argument("--result", required=True, help="State actual acceptance evidence, not just 'done'")
    finish.add_argument("--evidence", help="Commands, log path or other reproducible proof")
    finish.add_argument("--commit")
    sub.add_parser("list")
    a = parser.parse_args()
    tasks = tasks_from(read_events(ROOT))
    if a.action == "list":
        print(json.dumps(list(tasks.values()), indent=2))
        return
    status = tasks.get(a.task, {}).get("status")
    allowed = {"start": {None, "failed"}, "block": {"running", "blocked"},
               "resume": {"blocked"}, "fail": {"running", "blocked"}, "finish": {"running"}}
    if status not in allowed[a.action]:
        parser.error(f"Cannot {a.action} {a.task} from state {status or 'not started'}")
    if a.action == "start":
        emit("TASK_START", a.task, a.title, {"title": a.title})
    elif a.action == "finish":
        emit("TASK_DONE", a.task, a.result, {"evidence": a.evidence, "commit": a.commit})
    else:
        emit({"block": "BLOCKER", "resume": "TASK_RESUME", "fail": "TASK_FAILED"}[a.action], a.task, a.reason)


if __name__ == "__main__":
    main()
