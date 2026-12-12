"""Initialize a project with the approved workflow; never overwrite existing files."""
import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def initialize(target):
    target = Path(target).resolve()
    if target == ROOT:
        raise ValueError("Choose a different target directory")
    source = ROOT if (ROOT / "WORKFLOW.md").is_file() else ROOT / "docs/workflow"
    if not (source / "WORKFLOW.md").is_file():
        raise ValueError("Cannot locate workflow source")
    target.mkdir(parents=True, exist_ok=True)
    copied, skipped = [], []

    def copy(src, dest):
        if dest.exists() or dest.is_symlink():
            skipped.append(str(dest.relative_to(target)))
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        copied.append(str(dest.relative_to(target)))

    for name in ("WORKFLOW.md", "CHANGELOG.md"):
        copy(source / name, target / "docs/workflow" / name)
    for directory in ("protocols", "templates"):
        for path in sorted((source / directory).glob("*")):
            if path.is_file():
                copy(path, target / "docs/workflow" / directory / path.name)
    copy(source / "templates/AGENTS.md", target / "AGENTS.md")
    for name in ("PROJECT", "ROADMAP", "STATUS", "BACKLOG", "DECISIONS", "HANDOFF"):
        copy(source / f"templates/{name}.md", target / f"docs/{name}.md")
    for path in sorted((ROOT / "tools").glob("*.py")):
        copy(path, target / "tools" / path.name)
    for directory in ("src", "tests", "experiments", "artifacts", "tracking"):
        (target / directory).mkdir(exist_ok=True)
    # Tracking may contain private data. Ignore it by default; publish sanitized summaries deliberately.
    ignore = target / ".gitignore"
    if not ignore.exists():
        ignore.write_text("__pycache__/\n*.pyc\n.env\nartifacts/\ntracking/\n", encoding="utf-8")
        copied.append(".gitignore")
    else:
        skipped.append(".gitignore (review local tracking/artifact exclusions manually)")
    return copied, skipped


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("target", type=Path)
    a = p.parse_args()
    try:
        copied, skipped = initialize(a.target)
    except ValueError as exc:
        p.error(str(exc))
    print(f"Initialized {a.target.resolve()}: {len(copied)} files created")
    for file in skipped:
        print(f"[SKIP] {file}")
    print("Review project and roadmap; obtain owner approval. Integrate skipped files manually.")


if __name__ == "__main__":
    main()
