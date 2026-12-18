# Parcel snapshot comparison

Two county exports can have the same row count even after one parcel disappears and another takes its place. This Python example matches fictional records by parcel ID and reports changes field by field. Both files contain three parcels. The report shows **one removal, one addition and two field changes**.

A partial county download can make hundreds of properties appear to have vanished. In a [public records demonstration](https://github.com/Me-AU/engineering-case-studies/blob/main/cases/parcel-change.md), I validated each snapshot before comparing it with the last complete one.

The first live sample returned **75 distinct parcel IDs**. Repeating the three-page collection produced **zero changes**. I tested delivery retries with a simulated recipient. A [separate outage replay](https://me-au.github.io/engineering-case-studies/exports.html) shows why a failed download should leave the previous snapshot intact.

**Read the fictional comparison.** Compare [before.csv](before.csv) and [after.csv](after.csv) by parcel ID and four changes appear on three parcels.

- **P-101 · Unchanged.** Both files show 180,000 and R1. This parcel is absent from the report.
- **P-102 · Updated.** The assessed value rises from 240,000 to 250,000. Zoning changes from R1 to R2. Each change gets its own row.
- **P-103 · Removed.** Only the first file contains this parcel, valued at 325,000 with zoning C1.
- **P-104 · Added.** Only the second file contains this parcel, valued at 290,000 with zoning R1.

## Run the example

Use Python 3.10 or later in this folder. The example uses only the standard library.

```sh
python compare_snapshots.py before.csv after.csv
```

The [expected report](expected.csv) contains a separate row for each modified field. Membership changes leave the field and value columns empty.

```csv
parcel_id,change,field,before,after
P-102,updated,assessed_value,240000,250000
P-102,updated,zoning,R1,R2
P-103,removed,,,
P-104,added,,,
```

### Replay and verification

```sh
python compare_snapshots.py after.csv after.csv
python -m unittest -v
```

When the latest snapshot becomes the baseline, comparing it with itself emits only the header. Running the original pair again emits the same four changes. The caller chooses the baseline.

## Comparison rules

- Parcel IDs must be unique within a snapshot. Record order and surrounding whitespace do not affect comparisons.
- Assessed value is a nonnegative integer. Zoning is a text code.
- Duplicate IDs, missing fields, invalid values and empty snapshots fail before comparison. Rejecting an empty file keeps an incomplete export from looking like a mass removal.

A partial download can still contain valid rows. In the [wider change-detection workflow](https://github.com/Me-AU/engineering-case-studies/blob/main/cases/parcel-change.md), the caller needs to establish that the snapshot is complete before treating a missing ID as a removal. This command reads local files and prints a diff. Storage, notification delivery and retries are outside its scope.
