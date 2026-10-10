from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from smartguard.detection import run_detection
from smartguard.settings import ROOT as PROJECT_ROOT
from smartguard.simulator import generate_telemetry
from smartguard.storage import persist_predictions, summary
from smartguard.training import train


def main() -> None:
    parser = argparse.ArgumentParser(description="Exécute la démonstration SmartGuard de bout en bout")
    parser.add_argument("--samples", type=int, default=6000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--database-url", default=f"sqlite:///{(PROJECT_ROOT / 'data' / 'processed' / 'smartguard.db').as_posix()}")
    args = parser.parse_args()

    generated = PROJECT_ROOT / "data" / "generated" / "production.csv"
    processed = PROJECT_ROOT / "data" / "processed"
    artifacts = PROJECT_ROOT / "artifacts"
    generated.parent.mkdir(parents=True, exist_ok=True)
    frame = generate_telemetry(args.samples, args.seed)
    frame.to_csv(generated, index=False)
    model_path, metrics = train(generated, artifacts)
    predictions = run_detection(generated, model_path, processed)
    persist_predictions(predictions, args.database_url)
    result = {"data": str(generated), "model": str(model_path), "metrics": metrics["test"], "database": summary(args.database_url)}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

