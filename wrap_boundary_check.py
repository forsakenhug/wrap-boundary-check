"""Check measured height and drawn lines across a wrapping boundary."""
import argparse
import csv
import sys
from pathlib import Path

FIELDS = ["expected_lines", "measured_px", "drawn_lines"]


def check(path, boundary, line_height):
    seen = set()
    problems = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        if next(rows, None) != FIELDS:
            raise ValueError("expected CSV header: " + ",".join(FIELDS))
        for number, row in enumerate(rows, start=2):
            if len(row) != 3 or any(not c.isascii() or not c.isdecimal() for c in row):
                raise ValueError(f"row {number}: expected three nonnegative integers")
            lines, measured, drawn = map(int, row)
            if lines < 1 or lines in seen:
                raise ValueError(f"row {number}: expected_lines must be positive and unique")
            seen.add(lines)
            if measured != lines * line_height or drawn != lines:
                problems.append(f"{lines} lines: expected {lines * line_height}px and {lines} drawn; "
                                f"got {measured}px and {drawn}")
    missing = sorted(set(range(boundary, boundary + 3)) - seen)
    if missing:
        raise ValueError("missing boundary cases: " + ", ".join(map(str, missing)))
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=Path)
    parser.add_argument("--boundary", type=int, required=True)
    parser.add_argument("--line-height", type=int, required=True)
    args = parser.parse_args()
    if args.boundary < 1 or args.line_height < 1:
        parser.error("boundary and line height must be positive")
    try:
        problems = check(args.measurements, args.boundary, args.line_height)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"wrap-boundary-check: {exc}\n")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print("PASS: measured and drawn wrapping agree across the boundary")
    return 0


if __name__ == "__main__":
    sys.exit(main())
