from pathlib import Path

from smartguard.detection import run_detection
from smartguard.simulator import generate_telemetry
from smartguard.storage import persist_predictions, summary
from smartguard.training import train


def test_end_to_end_pipeline():
    runtime = Path("tests") / "runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    input_path = runtime / "production.csv"
    generate_telemetry(1200, seed=11).to_csv(input_path, index=False)
    model_path, report = train(input_path, runtime / "artifacts")
    result = run_detection(input_path, model_path, runtime / "processed")
    database_url = f"sqlite:///{(runtime / 'smartguard.db').resolve().as_posix()}"
    persisted = persist_predictions(result, database_url)
    assert persisted == 1200
    assert 0 <= report["test"]["ensemble"]["f1"] <= 1
    assert result["prediction"].sum() > 0
    assert summary(database_url)["measurements"] > 0
