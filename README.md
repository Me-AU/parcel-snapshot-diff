# Parcel snapshot comparison

A daily property feed can gain one parcel and lose another without changing its row count. A recipient needs to see exactly which records changed.

I designed the [monitoring pipeline](https://github.com/Me-AU/engineering-case-studies/blob/main/cases/parcel-change.md) around validated snapshots, SQLite state and a change export. This standalone comparison isolates the part that determines what goes into the report. [Replay a source outage](https://me-au.github.io/engineering-case-studies/exports.html) to see the related delivery problem.

Three parcels appear in each of two fictional exports. Counting rows would miss **one removal, one addition and two field changes**. This Python tool matches stable parcel IDs across snapshots and writes a deterministic CSV report.

Compare [before.csv](before.csv) and [after.csv](after.csv) by ID. The report treats a changed field differently from a parcel entering or leaving the export.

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

I built this self-contained example to illustrate one part of a [wider change-detection workflow](https://github.com/Me-AU/engineering-case-studies/blob/main/cases/parcel-change.md). The command reads local files and prints a diff. Storage, notification delivery and retries are outside its scope.
