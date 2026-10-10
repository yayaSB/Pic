from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .settings import ROOT


SENSORS = [
    "temperature_c",
    "vibration_mm_s",
    "pressure_bar",
    "power_kw",
    "rpm",
    "cycle_time_s",
]


def _intervals(n: int) -> list[tuple[int, int, str]]:
    width = max(24, n // 125)
    anchors = [0.25, 0.40, 0.55, 0.62, 0.66, 0.70, 0.74, 0.78, 0.82, 0.86, 0.90, 0.94, 0.97]
    kinds = [
        "bearing_wear", "cooling_failure", "pressure_leak",
        "bearing_wear", "cooling_failure", "pressure_leak", "motor_overload", "sensor_dropout",
        "bearing_wear", "cooling_failure", "pressure_leak", "motor_overload", "sensor_dropout",
    ]
    return [
        (min(n - width - 1, int(n * ratio)), min(n, int(n * ratio) + width), kind)
        for ratio, kind in zip(anchors, kinds)
    ]


def generate_telemetry(n: int = 6000, seed: int = 42) -> pd.DataFrame:
    if n < 600:
        raise ValueError("n doit être supérieur ou égal à 600 pour conserver les trois partitions temporelles")
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    load = 0.58 + 0.10 * np.sin(2 * np.pi * t / 420) + rng.normal(0, 0.025, n)
    shift = ((t // 1800) % 2) * 0.025

    frame = pd.DataFrame(
        {
            "timestamp": pd.date_range("2026-09-01", periods=n, freq="s", tz="UTC"),
            "machine_id": "M-01",
            "temperature_c": 62 + 14 * load + shift * 20 + rng.normal(0, 0.45, n),
            "vibration_mm_s": 1.35 + 1.1 * load + rng.normal(0, 0.08, n),
            "pressure_bar": 6.25 - 0.45 * load + rng.normal(0, 0.055, n),
            "power_kw": 10.8 + 8.4 * load + rng.normal(0, 0.25, n),
            "rpm": 1450 + 260 * load + rng.normal(0, 6.5, n),
            "cycle_time_s": 2.45 - 0.42 * load + rng.normal(0, 0.025, n),
            "is_anomaly": 0,
            "anomaly_type": "normal",
        }
    )

    for start, end, kind in _intervals(n):
        idx = frame.index[start:end]
        span = len(idx)
        ramp = np.linspace(0.2, 1.0, span)
        frame.loc[idx, "is_anomaly"] = 1
        frame.loc[idx, "anomaly_type"] = kind
        if kind == "bearing_wear":
            frame.loc[idx, "vibration_mm_s"] += 1.5 * ramp
            frame.loc[idx, "temperature_c"] += 3.5 * ramp
            frame.loc[idx, "power_kw"] += 0.8 * ramp
        elif kind == "cooling_failure":
            frame.loc[idx, "temperature_c"] += 8.0 * ramp
            frame.loc[idx, "pressure_bar"] += 0.35 * ramp
        elif kind == "pressure_leak":
            frame.loc[idx, "pressure_bar"] -= 1.15 * ramp
            frame.loc[idx, "cycle_time_s"] += 0.20 * ramp
            frame.loc[idx, "power_kw"] += 0.65 * ramp
        elif kind == "motor_overload":
            frame.loc[idx, "power_kw"] += 3.0 * ramp
            frame.loc[idx, "vibration_mm_s"] += 0.75 * ramp
            frame.loc[idx, "rpm"] -= 95 * ramp
        elif kind == "sensor_dropout":
            dropout = idx[::2]
            frame.loc[dropout, "vibration_mm_s"] = np.nan
            frame.loc[idx, "temperature_c"] += rng.normal(0, 2.0, span)

    return frame


def main() -> None:
    parser = argparse.ArgumentParser(description="Génère un flux industriel simulé")
    parser.add_argument("--samples", type=int, default=6000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=ROOT / "data" / "generated" / "production.csv")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    generate_telemetry(args.samples, args.seed).to_csv(args.output, index=False)
    print(f"{args.samples} mesures écrites dans {args.output}")


if __name__ == "__main__":
    main()
