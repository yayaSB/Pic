import pandas as pd

from smartguard.simulator import SENSORS, generate_telemetry


def test_simulator_is_deterministic_and_contains_anomalies():
    first = generate_telemetry(1200, seed=7)
    second = generate_telemetry(1200, seed=7)
    pd.testing.assert_frame_equal(first, second)
    assert set(SENSORS).issubset(first.columns)
    assert first["is_anomaly"].sum() > 0
    assert first["anomaly_type"].nunique() >= 5

