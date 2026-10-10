from __future__ import annotations

import numpy as np
import pandas as pd

from .simulator import SENSORS


def build_features(frame: pd.DataFrame, window: int = 30) -> pd.DataFrame:
    """Construit des variables causales, sans utiliser d'observation future."""
    missing = frame[SENSORS].isna().astype(float).add_suffix("__missing")
    values = frame[SENSORS].ffill().bfill()
    features = [values, missing]
    for size in (5, window):
        rolling = values.rolling(size, min_periods=1)
        features.append(rolling.mean().add_suffix(f"__mean_{size}"))
        features.append(rolling.std(ddof=0).fillna(0).add_suffix(f"__std_{size}"))
    features.append(values.diff().fillna(0).add_suffix("__delta"))
    result = pd.concat(features, axis=1)
    return result.replace([np.inf, -np.inf], np.nan).fillna(0)


def chronological_split(n_rows: int, train_ratio: float = 0.60, validation_ratio: float = 0.20) -> tuple[slice, slice, slice]:
    train_end = int(n_rows * train_ratio)
    validation_end = train_end + int(n_rows * validation_ratio)
    return slice(0, train_end), slice(train_end, validation_end), slice(validation_end, n_rows)

