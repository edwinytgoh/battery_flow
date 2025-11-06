"""Scoring matrix construction and validation for battery flow optimization.

This module builds scoring matrices from configuration and validates that all
required (Importer, Exporter) pairs have corresponding scores.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Tuple

import pandas as pd


def build_score_dataframe(cfg: Dict[str, Any]) -> pd.DataFrame:
    """Build a scoring DataFrame from configuration.

    Args:
        cfg: Configuration dictionary containing scoring_matrix.

    Returns:
        pd.DataFrame: A DataFrame with columns ["Importer", "Exporter", "Score"].

    Raises:
        ValueError: If `scoring_matrix` is missing or contains invalid entries.
    """
    records = cfg.get("scoring_matrix")
    if not isinstance(records, list):
        raise ValueError(
            "Config 'scoring_matrix' must be a list of objects, e.g., "
            "[{'importer': 'A', 'exporter': 'B', 'score': 100}, ...]"
        )

    try:
        score_df = pd.DataFrame(records, columns=["importer", "exporter", "score"])
        score_df = score_df.rename(
            columns={"importer": "Importer", "exporter": "Exporter", "score": "Score"}
        )
        score_df["Score"] = pd.to_numeric(score_df["Score"])
    except Exception as e:
        raise ValueError(f"Failed to parse 'scoring_matrix'. Details: {e}")

    if score_df.isnull().values.any():
        raise ValueError(
            f"Invalid or missing values in 'scoring_matrix'. Found: \n{score_df}"
        )

    return score_df.drop_duplicates()


def validate_score_coverage(
    template: pd.DataFrame, score: pd.DataFrame
) -> List[Tuple[str, str]]:
    """Validate that all template pairs have corresponding scores.

    Args:
        template: Template DataFrame with Importer and Exporter columns.
        score: Score DataFrame with Importer, Exporter, and Score columns.

    Returns:
        List of (Importer, Exporter) tuples missing from the score DataFrame.
    """
    pairs = template[["Importer", "Exporter"]].drop_duplicates()
    merged = pairs.merge(score, on=["Importer", "Exporter"], how="left")
    missing = merged[merged["Score"].isna()][["Importer", "Exporter"]]
    return list(map(tuple, missing.to_records(index=False)))
