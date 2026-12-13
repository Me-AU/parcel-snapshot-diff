"""Regression checks for the independently fabricated snapshot pair."""
import csv
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from compare_snapshots import read_snapshot


ROOT = Path(__file__).resolve().parent


def report(before, after):
    process = subprocess.run(
        [sys.executable, str(ROOT / "compare_snapshots.py"), str(before), str(after)],
        capture_output=True, text=True, check=True
    )
    return list(csv.reader(io.StringIO(process.stdout)))


class SnapshotChecks(unittest.TestCase):
    def test_field_changes_and_membership(self):
        result = report(ROOT / "before.csv", ROOT / "after.csv")
        with (ROOT / "expected.csv").open(newline="", encoding="utf-8") as stream:
            self.assertEqual(result, list(csv.reader(stream)))
        self.assertEqual(result[1:], [
            ["P-102", "updated", "assessed_value", "240000", "250000"],
            ["P-102", "updated", "zoning", "R1", "R2"],
            ["P-103", "removed", "", "", ""],
            ["P-104", "added", "", "", ""],
        ])

    def test_replay_has_header_only(self):
        result = report(ROOT / "after.csv", ROOT / "after.csv")
        self.assertEqual(result, [["parcel_id", "change", "field", "before", "after"]])

    def test_reordered_rows_and_whitespace_are_ignored(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "reordered.csv"
            p.write_text("parcel_id,assessed_value,zoning\nP-103,325000,C1\n"
                         " P-102 ,240000,R1 \nP-101,180000,R1\n", encoding="utf-8")
            self.assertEqual(len(report(ROOT / "before.csv", p)), 1)

    def test_fail_closed_on_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "invalid.csv"
            for rows in ["", "A,20,H\nA,22,H", "A,20,", "A,-1,H"]:
                with self.subTest(rows=rows):
                    p.write_text("parcel_id,assessed_value,zoning\n" + rows, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        read_snapshot(p)


if __name__ == "__main__":
    unittest.main()
