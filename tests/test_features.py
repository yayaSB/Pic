from smartguard.features import build_features, chronological_split
from smartguard.simulator import generate_telemetry


def test_features_are_finite_and_causal_shape():
    frame = generate_telemetry(900)
    features = build_features(frame)
    assert len(features) == len(frame)
    assert features.isna().sum().sum() == 0
    assert features.shape[1] > 20
    train, validation, test = chronological_split(len(frame))
    assert train.stop == 540
    assert validation.stop - validation.start == 180
    assert test.stop - test.start == 180

