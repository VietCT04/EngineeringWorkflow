"""Produce persistent local progress reports; optionally watch for important events."""
import argparse
import json
import time
from collections import Counter
from datetime import datetime, timezone
from event_logger import IMPORTANT, ROOT, read_events
from task_tracker import tasks_from


def render(events, root=ROOT, recent=None):
    tasks = tasks_from(events)
    counts = Counter(t["status"] for t in tasks.values())
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lines = [f"# Progress report — {stamp}", "", "## Executive summary", "",
             ", ".join(f"{counts[s]} {s}" for s in ("done", "running", "blocked", "failed")) + f"; {len(tasks)} tracked tasks.",
             "State is reconstructed from agent events, not independently verified.", ""]
    status = root / "docs/STATUS.md"
    if status.exists():
        lines += ["## Project status / next steps (maintained by agent)", "", status.read_text(encoding="utf-8").strip(), ""]
    else:
        lines += ["Next steps: not recorded; update docs/STATUS.md.", ""]
    lines += ["## Task history", ""]
    if not tasks:
        lines.append("No recorded tasks.")
    for t in tasks.values():
        lines += [f"- {t['id']} — {t['title']} ({t['status']})",
                  f"  - Start: {t['started_at'] or 'unknown'}; end: {t['ended_at'] or 'not ended'}",
                  f"  - Result: {t['result'] or 'not recorded'}; evidence: {t['evidence'] or 'not recorded'}; commit: {t['commit'] or 'not recorded'}"]
        if t['blocker']:
            lines.append(f"  - Blocker: {t['blocker']}")
    lines += ["", "## Technical events / metrics / decisions", ""]
    chosen = (recent if recent is not None else events)
    for e in chosen:
        lines.append(f"- {e['timestamp']} [{e['type']}] {e['task'] or '-'}: {e['message']} | {json.dumps(e['data'], ensure_ascii=True)}")
    if not chosen:
        lines.append("No new events.")
    lines += ["", "Full history: tracking/events.jsonl. See docs/DECISIONS.md and experiment records for additional rationale.", ""]
    return "\n".join(lines)


def publish(events, recent=None):
    content = render(events, recent=recent)
    folder = ROOT / "tracking/reports"
    folder.mkdir(parents=True, exist_ok=True)
    name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ.md")
    (folder / name).write_text(content, encoding="utf-8")
    print(content, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--watch", action="store_true")
    p.add_argument("--interval", type=float, default=1800)
    p.add_argument("--poll", type=float, default=2)
    a = p.parse_args()
    if a.interval <= 0 or a.poll <= 0:
        p.error("interval and poll must be positive")
    events = read_events()
    publish(events)
    if not a.watch:
        return
    seen = {e["id"] for e in events}
    since_report = []
    deadline = time.monotonic() + a.interval
    try:
        while True:
            time.sleep(min(a.poll, max(0, deadline - time.monotonic())))
            events = read_events()
            new = [e for e in events if e["id"] not in seen]
            seen.update(e["id"] for e in new)
            since_report.extend(new)
            for e in new:
                if e["type"] in IMPORTANT:
                    print(f"[URGENT] {json.dumps(e, ensure_ascii=True)}", flush=True)
            if time.monotonic() >= deadline:
                publish(events, since_report)
                since_report = []
                deadline = time.monotonic() + a.interval
    except KeyboardInterrupt:
        print("Report watcher stopped. Events remain in the ledger.", flush=True)


if __name__ == "__main__":
    main()
