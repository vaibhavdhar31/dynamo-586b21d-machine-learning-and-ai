#!/usr/bin/env python3
"""
Golden reference solution for git merge-strategy inference task.
Parses freeze tags, computes age/hunks/tip_date per branch,
applies the 6-rule priority cascade, writes /app/merge_results.txt.
"""
import subprocess
import re
from datetime import datetime

REPO_PATH = "/app/repo"
OUTPUT_PATH = "/app/merge_results.txt"


def run_git(*args):
    result = subprocess.run(
        ["git"] + list(args),
        cwd=REPO_PATH, capture_output=True, text=True, check=True
    )
    return result.stdout.strip()


def parse_date(date_str):
    date_str = date_str.strip()
    try:
        return datetime.fromisoformat(date_str).replace(tzinfo=None)
    except (ValueError, AttributeError):
        pass
    for fmt in ["%Y-%m-%d %H:%M:%S %z", "%Y-%m-%d %H:%M:%S"]:
        try:
            return datetime.strptime(date_str, fmt).replace(tzinfo=None)
        except ValueError:
            continue
    raise ValueError(f"Cannot parse date: {date_str}")


def get_freeze_windows():
    tags_output = run_git("tag", "-l", "freeze-*")
    if not tags_output:
        return []
    starts, ends = {}, {}
    for tag in tags_output.split("\n"):
        tag = tag.strip()
        if not tag:
            continue
        msg = run_git("tag", "-l", "--format=%(contents)", tag)
        date_match = re.search(r"(\d{4}-\d{2}-\d{2})", msg)
        if not date_match:
            date_str = run_git("log", "-1", "--format=%ai", tag)
            dt = parse_date(date_str)
        else:
            dt = datetime.strptime(date_match.group(1), "%Y-%m-%d")
        if "-start" in tag:
            starts[tag.replace("-start", "")] = dt
        elif "-end" in tag:
            ends[tag.replace("-end", "")] = dt
    windows = []
    for v in starts:
        if v in ends:
            windows.append((starts[v], ends[v]))
    return sorted(windows)


def is_in_freeze(dt, windows):
    for s, e in windows:
        if s <= dt <= e:
            return True
    return False


def determine_strategy(age, hunks, tip_date, windows):
    if age > 13 and hunks >= 5:
        return "take-theirs"
    if is_in_freeze(tip_date, windows):
        return "defer-to-codeowner"
    if age > 13:
        return "auto-rebase"
    if hunks >= 5:
        return "auto-rebase"
    if hunks <= 2:
        return "manual-three-way"
    return "take-ours"


def get_pending_branches():
    output = run_git("branch", "--list", "feature/pending-*")
    branches = []
    for line in output.split("\n"):
        name = line.strip().lstrip("* ")
        if name:
            branches.append(name)
    branches.sort()
    return branches


def analyze_branch(branch):
    tip_str = run_git("log", "-1", "--format=%aI", branch)
    tip_date = parse_date(tip_str)
    merge_base = run_git("merge-base", "main", branch)
    base_str = run_git("log", "-1", "--format=%aI", merge_base)
    base_date = parse_date(base_str)
    age = (tip_date - base_date).days
    if age < 0:
        age = abs(age)
    diff_out = run_git("diff", "--name-only", merge_base, branch)
    hunks = len([f for f in diff_out.split("\n") if f.strip()])
    if hunks == 0:
        hunks = 1
    return age, hunks, tip_date


def main():
    windows = get_freeze_windows()
    branches = get_pending_branches()
    results = []
    for branch in branches:
        age, hunks, tip_date = analyze_branch(branch)
        strategy = determine_strategy(age, hunks, tip_date, windows)
        results.append(f"{branch}:{strategy}")
    with open(OUTPUT_PATH, "w") as f:
        for line in results:
            f.write(line + "\n")
    print(f"Wrote {len(results)} predictions to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
