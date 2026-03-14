"""Export parsed receipts to CSV."""

import csv
import os
from receipt_parser import Receipt


DEFAULT_OUTPUT = os.getenv("OUTPUT_FILE", "receipts.csv")

FIELDS = ["date", "vendor", "amount", "currency", "subject", "from"]


def export_to_csv(receipts: list[Receipt], output_file: str = DEFAULT_OUTPUT) -> None:
    """Write receipts to a CSV file."""
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for r in receipts:
            writer.writerow({
                "date": r.date,
                "vendor": r.vendor,
                "amount": r.amount,
                "currency": r.currency,
                "subject": r.subject,
                "from": r.sender,
            })

    print(f"Exported {len(receipts)} receipts to {output_file}")
