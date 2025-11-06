"""Excel workbook loading and validation for battery flow optimization.

This module handles reading Excel workbooks, validating sheet and column presence,
detecting year columns, and renaming columns to canonical internal names.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Tuple

import pandas as pd


def load_workbook(
    cfg: Dict[str, Any],
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, List[int]]:
    """Load and validate an Excel workbook containing supply, demand, and template data.

    Args:
        cfg: Configuration dictionary containing paths, sheet names, and column mappings.

    Returns:
        A tuple containing:
            - supply_df (pd.DataFrame): DataFrame with supply data.
            - demand_df (pd.DataFrame): DataFrame with demand data.
            - template_df (pd.DataFrame): DataFrame with the trade flow template.
            - years (List[int]): List of detected or configured years.

    Raises:
        FileNotFoundError: If the input workbook does not exist.
        ValueError: If required sheets or columns are missing, or year detection fails.
    """
    path = Path(cfg["paths"]["input_excel"]).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"Input workbook not found: {path}")

    sheets = cfg["sheets"]
    cols = cfg["columns"]

    supply_df = pd.read_excel(path, sheets["supply"]).fillna(0)
    demand_df = pd.read_excel(path, sheets["demand"]).fillna(0)
    template_df = pd.read_excel(path, sheets["template"]).fillna(0)

    # Validate essential columns exist before renaming
    _ensure_columns(
        template_df,
        [cols["group_col"], cols["importer_col"], cols["exporter_col"]],
        where=f"template sheet '{sheets['template']}'",
    )
    _ensure_columns(
        supply_df,
        [cols["group_col"], cols["exporter_col"]],
        where=f"supply sheet '{sheets['supply']}'",
    )
    _ensure_columns(
        demand_df,
        [cols["group_col"], cols["importer_col"]],
        where=f"demand sheet '{sheets['demand']}'",
    )

    # Rename to canonical names for internal use
    supply_df = _rename_canonical(supply_df, cols)
    demand_df = _rename_canonical(demand_df, cols)
    template_df = _rename_canonical(template_df, cols)

    # Detect or validate years
    years = cfg.get("years")
    if years is None:
        years = _detect_years(supply_df, demand_df, template_df)
    else:
        _validate_years(years, supply_df, demand_df, template_df)

    return supply_df, demand_df, template_df, years


def _ensure_columns(df: pd.DataFrame, needed: List[str], where: str) -> None:
    """Validate that required columns exist in a DataFrame.

    Args:
        df: DataFrame to validate.
        needed: List of required column names.
        where: Description of the DataFrame location for error messages.

    Raises:
        ValueError: If any required columns are missing.
    """
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise ValueError(
            f"Missing columns in {where}: {missing}. Present: {list(df.columns)}"
        )


def _detect_years(
    supply: pd.DataFrame, demand: pd.DataFrame, template: pd.DataFrame
) -> List[int]:
    """Detect year columns present in all three DataFrames.

    Args:
        supply: Supply DataFrame.
        demand: Demand DataFrame.
        template: Template DataFrame.

    Returns:
        Sorted list of year integers found in all three DataFrames.

    Raises:
        ValueError: If no common year columns are found.
    """

    def extract_years(df: pd.DataFrame) -> set[int]:
        """Extract integer year columns from a DataFrame."""
        years: set[int] = set()
        for col in df.columns:
            if isinstance(col, int):
                years.add(col)
            else:
                # Some Excel readers produce str; try int cast
                try:
                    year_int = int(col)
                    if 2000 <= year_int <= 2100:
                        years.add(year_int)
                except Exception:
                    pass
        return years

    common = extract_years(supply) & extract_years(demand) & extract_years(template)
    if not common:
        raise ValueError(
            "Could not detect any integer year columns present in all three sheets."
        )
    return sorted(common)


def _validate_years(
    years: List[int],
    supply: pd.DataFrame,
    demand: pd.DataFrame,
    template: pd.DataFrame,
) -> None:
    """Validate that specified years exist in all DataFrames.

    Args:
        years: List of years to validate.
        supply: Supply DataFrame.
        demand: Demand DataFrame.
        template: Template DataFrame.

    Raises:
        ValueError: If any year is missing from any DataFrame.
    """
    for year in years:
        if (
            year not in supply.columns
            or year not in demand.columns
            or year not in template.columns
        ):
            raise ValueError(f"Year {year} not present in all sheets.")


def _rename_canonical(df: pd.DataFrame, cols: Dict[str, str]) -> pd.DataFrame:
    """Rename DataFrame columns to canonical internal names.

    Args:
        df: DataFrame to rename.
        cols: Column mapping from config.

    Returns:
        DataFrame with renamed columns.
    """
    rename_map = {
        cols["importer_col"]: "Importer",
        cols["exporter_col"]: "Exporter",
    }
    return df.rename(columns=rename_map)
