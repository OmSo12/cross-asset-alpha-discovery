from __future__ import annotations
import pandas as pd


def assert_temporal_split(train: pd.DataFrame, test: pd.DataFrame) -> None:
    """Fail loudly if the test period overlaps or precedes the training period."""
    if train.empty or test.empty:
        raise ValueError("Train and test sets must both be non-empty.")
    if train.index.max() >= test.index.min():
        raise ValueError("Train/test split overlaps or is not chronological.")


def validation_summary(train_result: dict, oos_result: dict) -> dict:
    return {
        "train_n": int(train_result.get("n", 0)),
        "oos_n": int(oos_result.get("n", 0)),
        "train_edge": float(train_result.get("return_edge", float("nan"))),
        "oos_edge": float(oos_result.get("return_edge", float("nan"))),
    }
