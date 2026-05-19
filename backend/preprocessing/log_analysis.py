import pandas as pd


def analyze_logs(csv_path: str) -> dict:
    df = pd.read_csv(csv_path)

    # Basic safety checks for required columns
    required = ["user", "login_time", "usb_inserted", "failed_login_count", "download_size", "pc"]
    for col in required:
        if col not in df.columns:
            df[col] = 0

    df["login_time"] = pd.to_datetime(df["login_time"], errors="coerce")
    df["hour"] = df["login_time"].dt.hour.fillna(12)
    df["late_night"] = ((df["hour"] > 22) | (df["hour"] < 5)).astype(int)

    # Unusual PC per user (most frequent is normal)
    most_common_pc = df.groupby("user")["pc"].agg(lambda x: x.mode()[0])
    df["unusual_pc"] = df.apply(
        lambda row: 0 if row["pc"] == most_common_pc.get(row["user"], row["pc"]) else 1,
        axis=1
    )

    download = pd.to_numeric(df["download_size"], errors="coerce").fillna(0)
    failed = pd.to_numeric(df["failed_login_count"], errors="coerce").fillna(0)

    params = {
        "total_rows": int(len(df)),
        "date_range": {
            "start": None if df["login_time"].isna().all() else str(df["login_time"].min()),
            "end": None if df["login_time"].isna().all() else str(df["login_time"].max()),
        },
        "rates": {
            "late_night_rate": float(df["late_night"].mean()),
            "usb_inserted_rate": float(pd.to_numeric(df["usb_inserted"], errors="coerce").fillna(0).mean()),
            "unusual_pc_rate": float(df["unusual_pc"].mean()),
            "failed_login_rate": float((failed >= 1).mean()),
        },
        "download_size": {
            "min": float(download.min()),
            "p50": float(download.quantile(0.5)),
            "p90": float(download.quantile(0.9)),
            "p99": float(download.quantile(0.99)),
            "max": float(download.max()),
        },
        "failed_login_count": {
            "min": float(failed.min()),
            "p50": float(failed.quantile(0.5)),
            "p90": float(failed.quantile(0.9)),
            "max": float(failed.max()),
        },
    }

    return params
