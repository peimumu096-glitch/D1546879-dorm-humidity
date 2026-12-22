from pathlib import Path

from src.storage import classify_humidity, count_numeric_fields_recursive, save_records


def prompt_float(label: str, default: float, minimum: float, maximum: float) -> float:
    """Prompt for a float within bounds, falling back safely on invalid input."""
    raw = input(f"{label} [{default}]: ").strip()
    if not raw:
        return default
    try:
        value = float(raw)
    except ValueError:
        print("輸入非數字，改用預設值。")
        return default
    if not (minimum <= value <= maximum):
        print(f"超出範圍 ({minimum}~{maximum})，改用預設值。")
        return default
    return value


def main() -> None:
    """Run offline CLI validation and export sample humidity records."""
    student_id = input("學號 [D1546879]: ").strip() or "D1546879"
    min_humidity = prompt_float("最低濕度門檻", 40.0, 0.0, 99.0)
    max_humidity = prompt_float("高濕門檻", 60.0, min_humidity + 1.0, 100.0)

    sample_readings = [
        {"meta": {"student_id": student_id}, "temperature": 25.0, "humidity": 56.0},
        {"meta": {"student_id": student_id}, "temperature": 27.0, "humidity": 68.0},
        {"meta": {"student_id": student_id}, "temperature": 24.0, "humidity": 32.0},
    ]

    records = []
    for item in sample_readings:
        state = classify_humidity(item["humidity"], min_humidity, max_humidity)
        numeric_count = count_numeric_fields_recursive(item)
        record = {
            "student_id": student_id,
            "temperature": item["temperature"],
            "humidity": item["humidity"],
            "state": state,
            "numeric_count": numeric_count,
        }
        records.append(record)
        print(
            f"{student_id} | T={record['temperature']:.1f}C | "
            f"H={record['humidity']:.1f}% | state={state} | fields={numeric_count}"
        )

    json_path, csv_path = save_records(records, Path("outputs"))
    print(f"已輸出: {json_path} 與 {csv_path}")


if __name__ == "__main__":
    main()