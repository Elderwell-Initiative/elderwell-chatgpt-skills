#!/usr/bin/env python3
"""Check paired M&D snapshots; does not judge fictional truth or semantic freshness."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import sys

FIELDS = {
    "format": ("Record format",),
    "case": ("Case ID", "Current case ID"),
    "branch": ("Branch", "Current branch"),
    "checkpoint": ("Checkpoint", "Current case checkpoint"),
    "event": ("Last completed event",),
    "status": ("Status",),
    "scene": ("Scene",),
    "time": ("Fictional time",),
    "pending": ("Pending action",),
}
STATUSES = {"prepared", "active", "paused", "stopped", "completed"}


def header(text: str) -> tuple[dict[str, str], list[str]]:
    top = re.split(r"^##\s", text, maxsplit=1, flags=re.MULTILINE)[0]
    values: dict[str, str] = {}
    errors: list[str] = []
    for field, labels in FIELDS.items():
        found = []
        for label in labels:
            found.extend(re.findall(r"^- " + re.escape(label) + r":[ \t]*(.*)$", top, re.MULTILINE))
        if len(found) != 1 or not found[0].strip():
            errors.append(f"header {field}: require one non-empty canonical field")
        else:
            values[field] = found[0].strip()
    return values, errors


def ledger(text: str) -> list[tuple[str, str]]:
    section = re.search(r"^## Event ledger[ \t]*\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    if section is None:
        return []
    rows = []
    for line in section.group(1).splitlines():
        cells = [cell.strip().strip(chr(96)) for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and re.fullmatch(r"E\d+", cells[0]):
            rows.append((cells[0], cells[1]))
    return rows


def validate(case_text: str, progress_text: str) -> list[str]:
    case, case_errors = header(case_text)
    progress, progress_errors = header(progress_text)
    errors = ["case: " + e for e in case_errors] + ["progress: " + e for e in progress_errors]
    for field in FIELDS:
        if field in case and field in progress and case[field] != progress[field]:
            errors.append(f"{field} differs: case={case[field]!r}, progress={progress[field]!r}")
    for name, snapshot in (("case", case), ("progress", progress)):
        if snapshot.get("format") != "2":
            errors.append(f"{name}: refresh legacy or invalid header to record format 2 before saving")
        if "checkpoint" in snapshot and not re.fullmatch(r"\d+", snapshot["checkpoint"]):
            errors.append(f"{name}: checkpoint must be a non-negative integer")
        if "event" in snapshot and not re.fullmatch(r"E\d+", snapshot["event"]):
            errors.append(f"{name}: last event must be an E-number")
        if "status" in snapshot and snapshot["status"] not in STATUSES:
            errors.append(f"{name}: unrecognised status")
    rows = ledger(case_text)
    if not rows:
        errors.append("case: event ledger has no E-number rows")
    else:
        events = [event for event, _ in rows]
        if len(set(events)) != len(events):
            errors.append("case: event IDs must be unique across retained branches")
        if case.get("event") != rows[-1][0]:
            errors.append("case: last completed event does not point to the final recorded event")
        if case.get("branch") != rows[-1][1]:
            errors.append("case: active branch differs from the latest event branch")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("progress", type=Path)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    try:
        errors = validate(args.case.read_text(encoding="utf-8"), args.progress.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as exc:
        print(f"Cannot read records: {exc}", file=sys.stderr)
        return 2
    note = "Structural check only; review latest events, character knowledge and pending consequences for semantic freshness."
    if args.as_json:
        print(json.dumps({"ok": not errors, "errors": errors, "note": note}))
    elif errors:
        print("Record check failed:\n" + "\n".join("- " + e for e in errors))
    else:
        print("Record headers and latest event agree. " + note)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
