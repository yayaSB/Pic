from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd


SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS telemetry (
    timestamp TEXT NOT NULL,
    machine_id TEXT NOT NULL,
    temperature_c REAL,
    vibration_mm_s REAL,
    pressure_bar REAL,
    power_kw REAL,
    rpm REAL,
    cycle_time_s REAL,
    anomaly_score REAL NOT NULL,
    prediction INTEGER NOT NULL,
    severity TEXT NOT NULL,
    explanation TEXT NOT NULL,
    model_version TEXT NOT NULL,
    PRIMARY KEY (timestamp, machine_id)
);
CREATE INDEX IF NOT EXISTS idx_telemetry_severity ON telemetry(severity, timestamp);
"""


def _sqlite_path(database_url: str) -> Path:
    prefix = "sqlite:///"
    if not database_url.startswith(prefix):
        raise ValueError("URL SQLite attendue")
    return Path(database_url[len(prefix):])


def persist_predictions(frame: pd.DataFrame, database_url: str, model_version: str = "1.0.0") -> int:
    if database_url.startswith("sqlite:///"):
        path = _sqlite_path(database_url)
        path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path)
        connection.executescript(SQLITE_SCHEMA)
        rows = []
        for row in frame.to_dict(orient="records"):
            rows.append(
                (
                    str(row["timestamp"]), row["machine_id"], row.get("temperature_c"), row.get("vibration_mm_s"),
                    row.get("pressure_bar"), row.get("power_kw"), row.get("rpm"), row.get("cycle_time_s"),
                    float(row["anomaly_score"]), int(row["prediction"]), row["severity"], row["explanation"], model_version,
                )
            )
        connection.executemany(
            """INSERT OR REPLACE INTO telemetry VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            rows,
        )
        connection.commit()
        connection.close()
        return len(rows)

    from sqlalchemy import create_engine

    engine = create_engine(database_url)
    database_frame = frame[
        [
            "timestamp", "machine_id", "temperature_c", "vibration_mm_s", "pressure_bar", "power_kw",
            "rpm", "cycle_time_s", "anomaly_score", "prediction", "severity", "explanation",
        ]
    ].copy()
    database_frame["model_version"] = model_version
    database_frame.to_sql("telemetry", engine, if_exists="append", index=False, method="multi", chunksize=500)
    return len(database_frame)


def query_latest(database_url: str, limit: int = 200, alerts_only: bool = False) -> list[dict[str, Any]]:
    limit = max(1, min(int(limit), 5000))
    where = " WHERE prediction = 1" if alerts_only else ""
    sql = f"SELECT * FROM telemetry{where} ORDER BY timestamp DESC LIMIT {limit}"
    if database_url.startswith("sqlite:///"):
        with sqlite3.connect(_sqlite_path(database_url)) as connection:
            connection.row_factory = sqlite3.Row
            return [dict(row) for row in connection.execute(sql).fetchall()]
    from sqlalchemy import create_engine, text

    with create_engine(database_url).connect() as connection:
        return [dict(row._mapping) for row in connection.execute(text(sql))]


def summary(database_url: str) -> dict[str, Any]:
    sql = """
        SELECT COUNT(*) AS measurements,
               COALESCE(SUM(prediction), 0) AS alerts,
               COALESCE(SUM(CASE WHEN severity = 'critical' THEN 1 ELSE 0 END), 0) AS critical,
               COALESCE(MAX(anomaly_score), 0) AS max_score
        FROM telemetry
    """
    if database_url.startswith("sqlite:///"):
        with sqlite3.connect(_sqlite_path(database_url)) as connection:
            connection.row_factory = sqlite3.Row
            row = dict(connection.execute(sql).fetchone())
    else:
        from sqlalchemy import create_engine, text

        with create_engine(database_url).connect() as connection:
            row = dict(connection.execute(text(sql)).one()._mapping)
    return {
        "measurements": int(row["measurements"]),
        "alerts": int(row["alerts"]),
        "critical": int(row["critical"]),
        "max_score": round(float(row["max_score"]), 3),
    }
