# Healthcare File Processing Pipeline

A Python automation tool that validates and routes incoming member benefit CSV files — built as a portfolio project targeting the **File Support Coordinator** role at Medefy Health.

## What It Does

Drops into any folder structure and processes CSV files through a full intake → validate → route pipeline:

- Scans `intake/` for new CSV files
- Validates every row against a required schema
- Moves clean files to `processed/`
- Quarantines invalid files to `quarantine/`
- Writes a detailed error log for every quarantined file
- Prints a summary report on completion

## Schema Validation Rules

Each row must have these fields — present, non-empty, and correctly formatted:

| Field | Rule |
|-------|------|
| `member_id` | Required, non-empty |
| `first_name` | Required, non-empty |
| `last_name` | Required, non-empty |
| `plan_code` | Required, non-empty |
| `effective_date` | Required, format `YYYY-MM-DD` |

## Usage

```bash
# Clone and run — no pip installs needed (standard library only)
git clone https://github.com/AlleywayNate/sandbox-medefy-health-healthcare-file-processing-pipeline.git
cd sandbox-medefy-health-healthcare-file-processing-pipeline

# Drop CSV files into intake/
cp your_members.csv intake/

# Run the pipeline
python3 medefy_pipeline.py
```

## Example Output

```
[*] Processing: members_valid.csv
    [+] PASSED: Moved to processed/
[*] Processing: members_invalid.csv
    [!] QUARANTINED: 4 error(s). Log → ERROR_members_invalid_20260315_014344.log

==============================
PIPELINE EXECUTION SUMMARY
==============================
Total Files Processed: 2
Files Passed:          1
Files Quarantined:     1
Total Rows Scanned:    6
==============================
```

## Folder Structure

```
project/
├── medefy_pipeline.py   # Main script
├── intake/              # Drop CSV files here
├── processed/           # Valid files land here
├── quarantine/          # Invalid files land here
└── logs/                # Error logs (one per quarantined file)
```

## Why This Project

File Support Coordinators at health tech companies like Medefy spend a large portion of their time on exactly this workflow — receiving member eligibility or benefit files from partners, validating them against a schema, routing the bad ones back with a clear explanation of what failed, and getting the good ones into the system. This project automates that process end-to-end.

**Zero external dependencies** — runs anywhere Python 3.6+ is installed, which matters in regulated healthcare environments where installing packages requires IT approval.

## Skills Demonstrated

- Python (standard library: `csv`, `pathlib`, `shutil`, `datetime`)
- File I/O and automated routing logic
- Schema validation and error reporting
- Audit trail / log generation
- Class-based architecture for maintainability
