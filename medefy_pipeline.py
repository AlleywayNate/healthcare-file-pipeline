import os
import csv
import shutil
from datetime import datetime
from pathlib import Path

# --- Configuration ---
INTAKE_DIR = Path("intake")
PROCESSED_DIR = Path("processed")
QUARANTINE_DIR = Path("quarantine")
LOGS_DIR = Path("logs")

REQUIRED_FIELDS = ["member_id", "first_name", "last_name", "plan_code", "effective_date"]

class HealthcareFileProcessor:
    def __init__(self):
        self.total_files = 0
        self.passed_files = 0
        self.quarantined_files = 0
        self.total_rows_processed = 0
        for folder in [INTAKE_DIR, PROCESSED_DIR, QUARANTINE_DIR, LOGS_DIR]:
            folder.mkdir(exist_ok=True)

    def validate_row(self, row, row_num):
        errors = []
        for field in REQUIRED_FIELDS:
            if field not in row or not row[field].strip():
                errors.append(f"Row {row_num}: Missing or empty field '{field}'")
        eff_date = row.get("effective_date", "").strip()
        if eff_date:
            try:
                datetime.strptime(eff_date, "%Y-%m-%d")
            except ValueError:
                errors.append(f"Row {row_num}: Invalid date format '{eff_date}' (Expected YYYY-MM-DD)")
        return errors

    def process_file(self, file_path):
        self.total_files += 1
        file_errors = []
        row_count = 0
        is_valid_file = True
        print(f"[*] Processing: {file_path.name}")
        try:
            with open(file_path, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    file_errors.append("File is empty or missing headers.")
                    is_valid_file = False
                else:
                    for i, row in enumerate(reader, start=2):
                        row_count += 1
                        row_errors = self.validate_row(row, i)
                        if row_errors:
                            file_errors.extend(row_errors)
                            is_valid_file = False
            self.total_rows_processed += row_count
            if is_valid_file:
                shutil.move(str(file_path), str(PROCESSED_DIR / file_path.name))
                self.passed_files += 1
                print(f"    [+] PASSED: Moved to {PROCESSED_DIR}/")
            else:
                self.quarantine_file(file_path, file_errors)
                self.quarantined_files += 1
        except Exception as e:
            print(f"    [!] CRITICAL ERROR reading {file_path.name}: {e}")
            self.quarantine_file(file_path, [str(e)])
            self.quarantined_files += 1

    def quarantine_file(self, file_path, errors):
        shutil.move(str(file_path), str(QUARANTINE_DIR / file_path.name))
        log_name = f"ERROR_{file_path.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        log_path = LOGS_DIR / log_name
        with open(log_path, 'w') as log_file:
            log_file.write(f"Validation Report for {file_path.name}\n")
            log_file.write(f"Processed at: {datetime.now().isoformat()}\n")
            log_file.write("-" * 40 + "\n")
            for err in errors:
                log_file.write(f"- {err}\n")
        print(f"    [!] QUARANTINED: {len(errors)} error(s). Log → {log_path.name}")

    def run(self):
        files = list(INTAKE_DIR.glob("*.csv"))
        if not files:
            print("No new CSV files found in intake/.")
            return
        for f in files:
            self.process_file(f)
        self.print_summary()

    def print_summary(self):
        print("\n" + "="*30)
        print("PIPELINE EXECUTION SUMMARY")
        print("="*30)
        print(f"Total Files Processed: {self.total_files}")
        print(f"Files Passed:          {self.passed_files}")
        print(f"Files Quarantined:     {self.quarantined_files}")
        print(f"Total Rows Scanned:    {self.total_rows_processed}")
        print("="*30 + "\n")

if __name__ == "__main__":
    processor = HealthcareFileProcessor()
    processor.run()
