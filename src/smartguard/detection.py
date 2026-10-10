from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd

from .features import build_features
from .models import ModelBundle
from .settings import ROOT


def score_frame(frame: pd.DataFrame, bundle: ModelBundle) -> pd.DataFrame:
    features = build_features(frame, window=bundle.window_size)
    scores = bundle.scores(features)
    result = frame.copy()
    result["score_isolation_forest"] = scores["isolation_forest"].to_numpy()
    result["score_pca_temporal"] = scores["pca_temporal"].to_numpy()
    result["anomaly_score"] = scores["ensemble"].to_numpy()
    result["prediction"] = (result["anomaly_score"] >= 1.0).astype(int)
    result["severity"] = pd.cut(
        result["anomaly_score"],
        bins=[-float("inf"), 1.0, 1.35, float("inf")],
        labels=["normal", "warning", "critical"],
        right=False,
    ).astype(str)
    result["explanation"] = [
        json.dumps(bundle.explain(row), ensure_ascii=False) if prediction else "[]"
        for (_, row), prediction in zip(frame.iterrows(), result["prediction"])
    ]
    return result


def run_detection(input_path: Path, model_path: Path, output_dir: Path) -> pd.DataFrame:
    frame = pd.read_csv(input_path, parse_dates=["timestamp"])
    bundle: ModelBundle = joblib.load(model_path)
    result = score_frame(frame, bundle)
    output_dir.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_dir / "predictions.csv", index=False)
    alerts = result.loc[result["prediction"] == 1].copy()
    with (output_dir / "alerts.jsonl").open("w", encoding="utf-8") as stream:
        for row in alerts.to_dict(orient="records"):
            row["timestamp"] = str(row["timestamp"])
            stream.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
    return result


if __name__ == "__main__":
    result = run_detection(
        ROOT / "data" / "generated" / "production.csv",
        ROOT / "artifacts" / "model_bundle.joblib",
        ROOT / "data" / "processed",
    )
    print(f"{int(result['prediction'].sum())} alertes produites")

