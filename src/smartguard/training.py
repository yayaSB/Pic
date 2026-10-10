from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd

from .features import build_features, chronological_split
from .models import fit_bundle, metric_row
from .settings import ROOT, load_project_config
from .simulator import SENSORS


def train(csv_path: Path, output_dir: Path) -> tuple[Path, dict]:
    frame = pd.read_csv(csv_path, parse_dates=["timestamp"])
    config = load_project_config()
    features = build_features(frame, window=int(config["window_size"]))
    train_slice, validation_slice, test_slice = chronological_split(len(frame))

    normal_train = frame.iloc[train_slice]["is_anomaly"].to_numpy() == 0
    train_features = features.iloc[train_slice].loc[normal_train]
    train_raw = frame.iloc[train_slice].loc[normal_train, SENSORS]
    bundle, validation_metrics = fit_bundle(
        train_features,
        features.iloc[validation_slice],
        frame.iloc[validation_slice]["is_anomaly"],
        train_raw,
        random_state=int(config["random_seed"]),
    )
    bundle.window_size = int(config["window_size"])

    test_scores = bundle.scores(features.iloc[test_slice])
    labels = frame.iloc[test_slice]["is_anomaly"].to_numpy()
    test_metrics = {
        "isolation_forest": metric_row(labels, test_scores["isolation_forest"].to_numpy(), bundle.thresholds["isolation_forest"]),
        "pca_temporal": metric_row(labels, test_scores["pca_temporal"].to_numpy(), bundle.thresholds["pca_temporal"]),
        "ensemble": metric_row(labels, test_scores["ensemble"].to_numpy(), 1.0),
    }
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "model_version": bundle.version,
        "random_seed": int(config["random_seed"]),
        "samples": len(frame),
        "features": len(bundle.feature_names),
        "split": {"train": train_slice.stop, "validation": validation_slice.stop - validation_slice.start, "test": test_slice.stop - test_slice.start},
        "validation": validation_metrics,
        "test": test_metrics,
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    model_path = output_dir / "model_bundle.joblib"
    joblib.dump(bundle, model_path)
    with (output_dir / "metrics.json").open("w", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
    return model_path, report


def main() -> None:
    parser = argparse.ArgumentParser(description="Entraîne et compare les modèles SmartGuard")
    parser.add_argument("--input", type=Path, default=ROOT / "data" / "generated" / "production.csv")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "artifacts")
    args = parser.parse_args()
    model_path, report = train(args.input, args.output_dir)
    print(json.dumps(report["test"], ensure_ascii=False, indent=2))
    print(f"Modèle sauvegardé : {model_path}")


if __name__ == "__main__":
    main()
