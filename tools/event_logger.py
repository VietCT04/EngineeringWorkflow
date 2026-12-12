"""Emit a single structured event to stdout and a local append-only JSONL ledger."""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parent.parent
IMPORTANT = {"RESULT", "BLOCKER", "REGRESSION", "ABANDONED", "MILESTONE", "TASK_FAILED"}


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def emit(kind, task=None, message="", data=None, root=ROOT):
    event = {"id": uuid4().hex, "timestamp": utc_now(), "type": kind.upper(),
             "task": task, "message": message, "data": data or {}}
    encoded = json.dumps(event, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    path = Path(root) / "tracking/events.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (encoded + "\n").encode("utf-8")
    # One append syscall per event on a local filesystem; independent workers own distinct task IDs.
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        if os.write(fd, payload) != len(payload):
            raise OSError("Incomplete event append; inspect the ledger")
    finally:
        os.close(fd)
    print(f"[{event['type']}] {encoded}", flush=True)
    return event


def read_events(root=ROOT):
    path = Path(root) / "tracking/events.jsonl"
    if not path.exists():
        return []
    events = []
    with path.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.endswith("\n"):
                # A writer may still be appending the final line; retry on the next read.
                continue
            try:
                event = json.loads(line)
                if not isinstance(event, dict) or not {"id", "timestamp", "type", "task", "message", "data"} <= event.keys():
                    raise ValueError("missing event fields")
                events.append(event)
            except ValueError as exc:
                raise ValueError(f"Invalid ledger entry at line {number}: {exc}") from exc
    return events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("type")
    p.add_argument("--task")
    p.add_argument("--message", required=True)
    p.add_argument("--data", default="{}", help="JSON object; avoid secrets")
    args = p.parse_args()
    try:
        data = json.loads(args.data)
        if not isinstance(data, dict):
            raise ValueError("--data must be a JSON object")
        emit(args.type, args.task, args.message, data)
    except ValueError as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
