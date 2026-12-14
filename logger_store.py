import csv
from datetime import datetime
from pathlib import Path
from typing import Any
FIELDNAMES = [
    "logged_at",
    "rate_date",
    "from_currency",
    "to_currency",
    "amount",
    "rate",
    "converted_amount",
]
def log_conversion(record: dict[str, Any], history_path: Path) -> Path:
    """Append a single conversion event to a CSV log file."""
    history_path.parent.mkdir(parents=True, exist_ok=True)
    file_exists = history_path.exists() and history_path.stat().st_size > 0
    row = {
        "logged_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "rate_date": record["rate_date"],
        "from_currency": record["from_currency"],
        "to_currency": record["to_currency"],
        "amount": f"{record['amount']:.4f}",
        "rate": f"{record['rate']:.6f}",
        "converted_amount": f"{record['converted_amount']:.2f}",
    }
    with history_path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)
    return history_path