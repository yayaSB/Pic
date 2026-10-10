from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score, precision_recall_fscore_support
from sklearn.preprocessing import RobustScaler


def _select_threshold(scores: np.ndarray, labels: np.ndarray) -> float:
    candidates = np.quantile(scores, np.linspace(0.80, 0.995, 100))
    best = (0.0, float(candidates[-1]))
    for threshold in np.unique(candidates):
        prediction = scores >= threshold
        _, _, f1, _ = precision_recall_fscore_support(labels, prediction, average="binary", zero_division=0)
        if f1 > best[0]:
            best = (float(f1), float(threshold))
    return best[1]


def metric_row(labels: np.ndarray, scores: np.ndarray, threshold: float) -> dict[str, float]:
    prediction = scores >= threshold
    precision, recall, f1, _ = precision_recall_fscore_support(
        labels, prediction, average="binary", zero_division=0
    )
    normal = labels == 0
    false_alarm_rate = float(prediction[normal].mean()) if normal.any() else 0.0
    return {
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1": round(float(f1), 4),
        "auc_pr": round(float(average_precision_score(labels, scores)), 4),
        "false_alarm_rate": round(false_alarm_rate, 4),
        "threshold": round(float(threshold), 6),
    }


@dataclass
class ModelBundle:
    feature_names: list[str]
    scaler: RobustScaler
    isolation_forest: IsolationForest
    pca: PCA
    thresholds: dict[str, float]
    score_scales: dict[str, tuple[float, float]]
    raw_sensor_median: dict[str, float]
    raw_sensor_iqr: dict[str, float]
    ensemble_weight: float
    window_size: int = 30
    version: str = "1.0.0"

    def scores(self, features: pd.DataFrame) -> pd.DataFrame:
        matrix = self.scaler.transform(features[self.feature_names])
        isolation = -self.isolation_forest.score_samples(matrix)
        projected = self.pca.inverse_transform(self.pca.transform(matrix))
        pca_error = np.mean(np.square(matrix - projected), axis=1)
        result = pd.DataFrame({"isolation_forest": isolation, "pca_temporal": pca_error}, index=features.index)
        normalized: dict[str, pd.Series] = {}
        for name in result.columns:
            low, high = self.score_scales[name]
            normalized[name] = ((result[name] - low) / max(high - low, 1e-9)).clip(lower=0)
        result["ensemble"] = (
            self.ensemble_weight * normalized["isolation_forest"]
            + (1.0 - self.ensemble_weight) * normalized["pca_temporal"]
        )
        return result

    def explain(self, raw_row: pd.Series, limit: int = 3) -> list[dict[str, float | str]]:
        contributions = []
        for sensor, median in self.raw_sensor_median.items():
            value = raw_row.get(sensor)
            if pd.isna(value):
                score = 5.0
            else:
                score = abs(float(value) - median) / max(self.raw_sensor_iqr[sensor], 1e-9)
            contributions.append({"sensor": sensor, "contribution": round(float(score), 3)})
        return sorted(contributions, key=lambda item: float(item["contribution"]), reverse=True)[:limit]


def fit_bundle(
    train_features: pd.DataFrame,
    validation_features: pd.DataFrame,
    validation_labels: Iterable[int],
    train_raw: pd.DataFrame,
    random_state: int = 42,
) -> tuple[ModelBundle, dict[str, dict[str, float]]]:
    scaler = RobustScaler()
    x_train = scaler.fit_transform(train_features)
    x_validation = scaler.transform(validation_features)

    isolation = IsolationForest(
        n_estimators=180,
        contamination="auto",
        max_samples="auto",
        random_state=random_state,
        n_jobs=1,
    ).fit(x_train)
    components = max(2, min(12, x_train.shape[1] // 3, x_train.shape[0] - 1))
    pca = PCA(n_components=components, random_state=random_state).fit(x_train)

    if_score = -isolation.score_samples(x_validation)
    reconstruction = pca.inverse_transform(pca.transform(x_validation))
    pca_score = np.mean(np.square(x_validation - reconstruction), axis=1)
    labels = np.asarray(list(validation_labels), dtype=int)
    thresholds = {
        "isolation_forest": _select_threshold(if_score, labels),
        "pca_temporal": _select_threshold(pca_score, labels),
    }
    scales = {
        "isolation_forest": (float(np.median(if_score)), thresholds["isolation_forest"]),
        "pca_temporal": (float(np.median(pca_score)), thresholds["pca_temporal"]),
    }
    normalized_if = np.clip((if_score - scales["isolation_forest"][0]) / max(scales["isolation_forest"][1] - scales["isolation_forest"][0], 1e-9), 0, None)
    normalized_pca = np.clip((pca_score - scales["pca_temporal"][0]) / max(scales["pca_temporal"][1] - scales["pca_temporal"][0], 1e-9), 0, None)
    best_weight, best_f1 = 0.0, -1.0
    for weight in np.linspace(0, 1, 21):
        prediction = (weight * normalized_if + (1 - weight) * normalized_pca) >= 1.0
        _, _, f1, _ = precision_recall_fscore_support(labels, prediction, average="binary", zero_division=0)
        if float(f1) > best_f1:
            best_weight, best_f1 = float(weight), float(f1)
    bundle = ModelBundle(
        feature_names=list(train_features.columns),
        scaler=scaler,
        isolation_forest=isolation,
        pca=pca,
        thresholds=thresholds,
        score_scales=scales,
        raw_sensor_median=train_raw.median(numeric_only=True).to_dict(),
        raw_sensor_iqr=(train_raw.quantile(0.75, numeric_only=True) - train_raw.quantile(0.25, numeric_only=True)).to_dict(),
        ensemble_weight=best_weight,
    )
    validation_scores = bundle.scores(validation_features)
    metrics = {
        "isolation_forest": metric_row(labels, validation_scores["isolation_forest"].to_numpy(), thresholds["isolation_forest"]),
        "pca_temporal": metric_row(labels, validation_scores["pca_temporal"].to_numpy(), thresholds["pca_temporal"]),
        "ensemble": metric_row(labels, validation_scores["ensemble"].to_numpy(), 1.0),
    }
    return bundle, metrics
