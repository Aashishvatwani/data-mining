import csv


def parse_raw_line(line: str) -> dict | None:
    # Expected format:
    # 2026-05-19 09:12:10 | user=ALICE | pc=PC-1001 | usb=0 | failed=0 | download=18000
    parts = [p.strip() for p in line.split("|") if p.strip()]
    if not parts:
        return None

    login_time = parts[0]
    values = {
        "login_time": login_time,
        "user": "unknown",
        "pc": "unknown",
        "usb_inserted": 0,
        "failed_login_count": 0,
        "download_size": 0,
        "is_threat": 0,
    }

    for item in parts[1:]:
        if "=" not in item:
            continue
        key, raw_value = item.split("=", 1)
        key = key.strip().lower()
        value = raw_value.strip()
        if key == "user":
            values["user"] = value
        elif key == "pc":
            values["pc"] = value
        elif key == "usb":
            values["usb_inserted"] = int(value)
        elif key == "failed":
            values["failed_login_count"] = int(value)
        elif key == "download":
            values["download_size"] = float(value)
        elif key == "threat":
            values["is_threat"] = int(value)

    return values


def raw_to_csv(raw_path: str, csv_path: str) -> int:
    rows = []
    with open(raw_path, "r", encoding="utf-8") as f:
        for line in f:
            clean = line.strip()
            if not clean or clean.startswith("#"):
                continue
            row = parse_raw_line(clean)
            if row:
                rows.append(row)

    fieldnames = [
        "user",
        "login_time",
        "usb_inserted",
        "is_threat",
        "download_size",
        "failed_login_count",
        "pc",
    ]

    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return len(rows)
