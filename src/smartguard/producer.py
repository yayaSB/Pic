from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import pandas as pd
from kafka import KafkaProducer

from .settings import ROOT


def main() -> None:
    parser = argparse.ArgumentParser(description="Rejoue les mesures dans Kafka/Redpanda")
    parser.add_argument("--input", type=Path, default=ROOT / "data" / "generated" / "production.csv")
    parser.add_argument("--bootstrap", default="localhost:19092")
    parser.add_argument("--topic", default="factory.telemetry")
    parser.add_argument("--speed", type=float, default=10.0, help="Facteur d'accélération du rejeu")
    args = parser.parse_args()
    producer = KafkaProducer(
        bootstrap_servers=args.bootstrap,
        value_serializer=lambda value: json.dumps(value, default=str).encode("utf-8"),
    )
    frame = pd.read_csv(args.input)
    delay = 1.0 / max(args.speed, 0.1)
    for row in frame.to_dict(orient="records"):
        producer.send(args.topic, row)
        time.sleep(delay)
    producer.flush()


if __name__ == "__main__":
    main()

