#!/usr/bin/env python3
# pyright: reportImplicitStringConcatenation=false,reportUnusedCallResult=false

import argparse
import csv
import sys
from itertools import pairwise


class Args(argparse.Namespace):
    files: list[str]
    fix: bool = False


def parse_args():
    parser = argparse.ArgumentParser(
        description="Check that CSV files are sorted by first column, "
        "have unique first-column values, and have no leading/trailing "
        "whitespace in any field",
    )
    parser.add_argument("files", nargs="+", help="CSV files to check")
    parser.add_argument(
        "--fix",
        action="store_true",
        help="rewrite files sorted by first column with whitespace stripped",
    )
    return parser.parse_args(namespace=Args)


def check_file(path: str, fix: bool = False) -> list[str]:
    errors: list[str] = []

    with open(path, newline="") as fd:
        rows = list(csv.reader(fd))

    if not rows:
        return errors

    header, data = rows[0], rows[1:]

    for lineno, row in enumerate(data, start=2):
        for field in row:
            if field != field.strip():
                errors.append(
                    f"{path}:{lineno}: field {field!r} has leading/trailing whitespace"
                )

    keys = [row[0].lower() for row in data if row]
    for lineno, (prev, cur) in enumerate(pairwise(keys), start=3):
        if cur < prev:
            errors.append(
                f"{path}:{lineno}: rows are not sorted ({cur!r} follows {prev!r})"
            )

    seen = {}
    for lineno, row in enumerate(data, start=2):
        if not row:
            continue
        key = row[0].lower()
        if key in seen:
            errors.append(
                f"{path}:{lineno}: duplicate key {row[0]!r} (first seen on line {seen[key]})"
            )
        else:
            seen[key] = lineno

    if fix and not any("duplicate key" in error for error in errors):
        fixed_data = sorted(
            (tuple(field.strip() for field in row) for row in data if row),
            key=lambda row: row[0].lower(),
        )
        if fixed_data != [tuple(row) for row in data if row]:
            with open(path, "w", newline="") as fd:
                writer = csv.writer(fd, lineterminator="\n")
                writer.writerow(header)
                writer.writerows(fixed_data)
            errors = [error for error in errors if "duplicate key" in error]

    return errors


def main():
    args = parse_args()

    all_errors: list[str] = []
    for path in args.files:
        all_errors.extend(check_file(path, fix=args.fix))

    for error in all_errors:
        print(error, file=sys.stderr)

    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main())
