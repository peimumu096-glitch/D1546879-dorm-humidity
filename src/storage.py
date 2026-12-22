import csv
import json
from pathlib import Path


def count_numeric_fields_recursive(data, depth: int = 0, max_depth: int = 5) -> int:
    """Recursively count numeric fields in nested dicts/lists with a depth guard."""
    if depth >= max_depth:
        return 0
    if isinstance(data, dict):
        return sum(
            count_numeric_fields_recursive(value, depth + 1, max_depth)
            for value in data.values()
        )
    if isinstance(data, list):
        return sum(
            count_numeric_fields_recursive(item, depth + 1, max_depth)
            for item in data
        )
    if isinstance(data, (int, float)) and not isinstance(data, bool):
        return 1
    return 0


def classify_humidity(humidity: float, min_humidity: float, max_humidity: float) -> str:
    """Classify humidity reading into error, safe, or high."""
    if humidity < min_humidity:
        return "error"
    if humidity > max_humidity:
        return "high"
    return "safe"


def save_records(records: list[dict], output_dir: Path) -> tuple[Path, Path]:
    """Save sensor records to JSON and CSV files using context managers."""
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "humidity_log.json"
    csv_path = output_dir / "humidity_log.csv"

    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(records, handle, ensure_ascii=False, indent=2)

    fieldnames = ["student_id", "temperature", "humidity", "state", "numeric_count"]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    return json_path, csv_path