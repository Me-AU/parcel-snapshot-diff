"""Compare two nonempty parcel exports and write a change report to stdout."""

import argparse
import csv
import sys
from pathlib import Path


PARCEL_FIELDS = ("assessed_value", "zoning")


def read_snapshot(path: Path) -> dict[str, dict[str, int | str]]:
    records = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["parcel_id", *PARCEL_FIELDS]:
            raise ValueError(f"{path.name} must have parcel_id, assessed_value, and zoning columns")
        for row in reader:
            if None in row or not all(value and value.strip() for value in row.values()):
                raise ValueError(f"Incomplete record in {path.name} at line {reader.line_num}")
            parcel_id = row["parcel_id"].strip()
            if parcel_id in records:
                raise ValueError(f"Duplicate parcel ID in {path.name} at line {reader.line_num}")
            try:
                assessed_value = int(row["assessed_value"])
                if assessed_value < 0:
                    raise ValueError
            except ValueError:
                raise ValueError(
                    f"Invalid assessed value in {path.name} at line {reader.line_num}"
                ) from None
            records[parcel_id] = {
                "assessed_value": assessed_value,
                "zoning": row["zoning"].strip(),
            }
    if not records:
        raise ValueError(f"{path.name} has no parcel records")
    return records


def compare(before, after):
    for parcel_id in sorted(before.keys() | after.keys()):
        if parcel_id not in before:
            yield parcel_id, "added", "", "", ""
        elif parcel_id not in after:
            yield parcel_id, "removed", "", "", ""
        else:
            for field in PARCEL_FIELDS:
                old, new = before[parcel_id][field], after[parcel_id][field]
                if old != new:
                    yield parcel_id, "updated", field, old, new


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        before = read_snapshot(args.before)
        after = read_snapshot(args.after)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"{error}\n")
    report = csv.writer(sys.stdout, lineterminator="\n")
    report.writerow(("parcel_id", "change", "field", "before", "after"))
    report.writerows(compare(before, after))


if __name__ == "__main__":
    main()
