"""Linear program solver for battery flow optimization.

This module solves the trade flow optimization problem using scipy's HiGHS linear
programming solver. The objective is to maximize score-weighted flows subject to
supply capacity and demand balance constraints.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import linprog


def solve_year_linprog(
    template: pd.DataFrame,
    supply: pd.DataFrame,
    demand: pd.DataFrame,
    score: pd.DataFrame,
    year: int,
    *,
    loss_rate: float = 0.05,
) -> np.ndarray:
    """Solve the linear program for a single year.

    Optimizes bilateral trade flows to maximize the sum of (flow × score) subject to:
    - Nonnegativity: flow ≥ 0
    - Exporter capacity: sum of exports from each exporter ≤ supply × (1 - loss_rate)
    - Importer balance: sum of imports to each importer = demand

    Args:
        template: DataFrame defining allowed (Exporter, Importer) pairs. Row order is preserved.
        supply: Supply DataFrame with Exporter and year columns.
        demand: Demand DataFrame with Importer and year columns.
        score: Score DataFrame with Importer, Exporter, and Score columns.
        year: Year column to optimize.
        loss_rate: Fraction of supply lost during processing (default 0.05).

    Returns:
        np.ndarray: A NumPy array of the optimal trade flows, aligned with the
            row order of the input `template` DataFrame.

    Raises:
        ValueError: If `year` is not found in the template's columns or if scores
            are missing for any (Importer, Exporter) pairs defined in the template.
        RuntimeError: If the linear program solver fails to find an optimal solution.
    """
    if year not in template.columns:
        raise ValueError(f"Year {year} not found in template columns")

    # Merge scores into the template pairs to get the objective coefficients
    pairs = template[["Importer", "Exporter"]].copy()
    pairs = pairs.merge(score, on=["Importer", "Exporter"], how="left")
    if pairs["Score"].isna().any():
        missing = pairs[pairs["Score"].isna()][["Importer", "Exporter"]]
        missing_list = list(map(tuple, missing.to_records(index=False)))
        raise ValueError(f"Missing Score for pairs: {missing_list}")

    # The objective is to maximize the sum of (flow * score).
    # Since linprog minimizes, we use the negative of the scores.
    objective_coefficients = -pairs["Score"].to_numpy(dtype=float)

    # Aggregate demand and supply by region for building constraints
    demand_by_region = (
        demand[["Importer", year]]
        .groupby("Importer")
        .sum(numeric_only=True)
        .rename(columns={year: "Demand"})
    )
    supply_by_region = (
        supply[["Exporter", year]]
        .groupby("Exporter")
        .sum(numeric_only=True)
        .rename(columns={year: "Supply"})
    )

    # --- Build Constraint Matrices ---
    num_flows = len(pairs)
    importers = demand_by_region.index.tolist()
    exporters = supply_by_region.index.tolist()

    # Equality constraints: sum of imports for each importer == their demand
    # A_eq @ x = b_eq
    equality_matrix = np.zeros((len(importers), num_flows), dtype=float)
    for i, importer in enumerate(importers):
        equality_matrix[i, pairs["Importer"] == importer] = 1.0
    equality_bounds = demand_by_region["Demand"].to_numpy(dtype=float)

    # Inequality constraints: sum of exports for each exporter <= their supply
    # A_ub @ x <= b_ub
    inequality_matrix = np.zeros((len(exporters), num_flows), dtype=float)
    for i, exporter in enumerate(exporters):
        inequality_matrix[i, pairs["Exporter"] == exporter] = 1.0
    inequality_bounds = supply_by_region["Supply"].to_numpy(dtype=float) * (
        1.0 - float(loss_rate)
    )

    # All flows must be non-negative
    bounds = (0.0, None)

    # Solve the linear program
    result = linprog(
        c=objective_coefficients,
        A_ub=inequality_matrix,
        b_ub=inequality_bounds,
        A_eq=equality_matrix,
        b_eq=equality_bounds,
        bounds=bounds,
        method="highs",
    )
    if not result.success:
        raise RuntimeError(f"LP failed for year {year}: {result.message}")

    return result.x
