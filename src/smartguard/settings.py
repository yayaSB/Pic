from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv(
        "SMARTGUARD_DATABASE_URL",
        f"sqlite:///{(ROOT / 'data' / 'processed' / 'smartguard.db').as_posix()}",
    )
    kafka_bootstrap: str = os.getenv("SMARTGUARD_KAFKA_BOOTSTRAP", "localhost:19092")
    kafka_topic: str = os.getenv("SMARTGUARD_KAFKA_TOPIC", "factory.telemetry")
    model_path: Path = Path(
        os.getenv("SMARTGUARD_MODEL_PATH", str(ROOT / "artifacts" / "model_bundle.joblib"))
    )


def load_project_config() -> dict:
    with (ROOT / "config" / "project.json").open(encoding="utf-8") as stream:
        return json.load(stream)

