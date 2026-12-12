# Parcel snapshot comparison

A standalone example of identifying material changes between two parcel exports. It compares fabricated records by parcel ID and writes additions, removals and changes to a deterministic CSV report. Each changed field is listed separately so a reviewer can see why a parcel was flagged.

## Run the example

From this folder, run with Python 3.10 or later. The example uses only the standard library.

```sh
python compare_snapshots.py before.csv after.csv
```

The [expected report](expected.csv) shows one modified parcel, one removed parcel and one addition. Comparing a snapshot with itself produces a header and no changes. To save output, redirect stdout to a file.

## Comparison rules

- Parcel IDs are unique within a snapshot.
- The demo compares assessed value as a nonnegative integer and zoning as a text code. Record order and surrounding whitespace do not produce changes.
- Duplicate IDs, missing fields and empty snapshots fail before comparison. Allowing an empty replacement snapshot would make it easy to mistake a failed export for a mass removal.

The parcel IDs and values are fabricated. This example uses independent code and demonstrates the comparison step on exported CSV files.
