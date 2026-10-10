from __future__ import annotations

import argparse
import json
from collections import deque

import joblib
import pandas as pd
from kafka import KafkaConsumer

from .detection import score_frame
from .models import ModelBundle
from .settings import ROOT
from .storage import persist_predictions


def main() -> None:
    parser = argparse.ArgumentParser(description="Détection en continu depuis Kafka/Redpanda")
    parser.add_argument("--bootstrap", default="localhost:19092")
    parser.add_argument("--topic", default="factory.telemetry")
    parser.add_argument("--database-url", default=f"sqlite:///{(ROOT / 'data' / 'processed' / 'smartguard.db').as_posix()}")
    parser.add_argument("--model", default=str(ROOT / "artifacts" / "model_bundle.joblib"))
    args = parser.parse_args()

    bundle: ModelBundle = joblib.load(args.model)
    history: deque[dict] = deque(maxlen=bundle.window_size)
    consumer = KafkaConsumer(
        args.topic,
        bootstrap_servers=args.bootstrap,
        group_id="smartguard-detector-v1",
        auto_offset_reset="earliest",
        value_deserializer=lambda payload: json.loads(payload.decode("utf-8")),
        enable_auto_commit=True,
    )
    for message in consumer:
        history.append(message.value)
        scored = score_frame(pd.DataFrame(history), bundle).tail(1)
        persist_predictions(scored, args.database_url, bundle.version)
        row = scored.iloc[0]
        if int(row["prediction"]) == 1:
            print(json.dumps({"timestamp": str(row["timestamp"]), "severity": row["severity"], "score": row["anomaly_score"], "explanation": row["explanation"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()

