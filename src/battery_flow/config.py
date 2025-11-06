"""Configuration loading and validation for battery flow optimization.

This module loads YAML configuration files and applies defaults for sheet names,
column mappings, and loss rates. It supports both inline scoring matrices and
external scoring matrix files.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import yaml

DEFAULT_COLUMNS = {
    "group_col": "Unnamed: 0",
    "importer_col": "Unnamed: 1",
    "exporter_col": "Years",
}

DEFAULT_SHEETS = {
    "supply": "1 - Supply",
    "demand": "1 - Demand",
    "template": "1 - Output",
}


def load_config(path: Path | str) -> Dict[str, Any]:
    """Load and validate a YAML configuration file.

    Args:
        path: Path to the YAML configuration file.

    Returns:
        Dictionary containing validated configuration with defaults applied.

    Raises:
        FileNotFoundError: If the config file does not exist.
        ValueError: If the YAML is malformed or required keys are missing.
    """
    p = Path(path).expanduser().resolve()
    if not p.exists():
        raise FileNotFoundError(f"Config file not found: {p}")
    text = p.read_text(encoding="utf-8")
    try:
        cfg = yaml.safe_load(text) or {}
    except yaml.YAMLError as e:
        raise ValueError(f"YAML parse error in {p}: {e}")

    # Defaults
    cfg.setdefault("paths", {})
    cfg.setdefault("sheets", {})
    cfg.setdefault("columns", {})

    for k, v in DEFAULT_SHEETS.items():
        cfg["sheets"].setdefault(k, v)
    for k, v in DEFAULT_COLUMNS.items():
        cfg["columns"].setdefault(k, v)

    _validate_required_keys(cfg)
    _normalize_years(cfg)
    _set_defaults(cfg)
    _resolve_scoring_matrix(cfg)

    return cfg


def _validate_required_keys(cfg: Dict[str, Any]) -> None:
    """Validate that required configuration keys are present.

    Args:
        cfg: Configuration dictionary to validate.

    Raises:
        ValueError: If required keys are missing.
    """
    if "paths" not in cfg or "input_excel" not in cfg["paths"]:
        raise ValueError("Config must include paths.input_excel")


def _normalize_years(cfg: Dict[str, Any]) -> None:
    """Normalize the years list to integers.

    Args:
        cfg: Configuration dictionary to normalize.

    Raises:
        ValueError: If year values cannot be converted to integers.
    """
    years = cfg.get("years")
    if years is not None:
        try:
            cfg["years"] = [int(y) for y in years]
        except Exception as e:
            raise ValueError(f"Config years must be integers, got {years!r}: {e}")


def _set_defaults(cfg: Dict[str, Any]) -> None:
    """Apply default values for optional configuration keys.

    Args:
        cfg: Configuration dictionary to apply defaults to.
    """
    if "output_excel" not in cfg["paths"]:
        inp = Path(cfg["paths"]["input_excel"]).expanduser()
        cfg["paths"]["output_excel"] = str(inp.with_name("Output_Trade_Flows.xlsx"))

    if "loss_rate" not in cfg:
        cfg["loss_rate"] = 0.05


def _resolve_scoring_matrix(cfg: Dict[str, Any]) -> None:
    """Resolve the scoring matrix from either inline config or external file.

    Args:
        cfg: Configuration dictionary to resolve scoring matrix for.

    Raises:
        ValueError: If scoring_matrix is not provided and no scoring_matrix_file exists.
        FileNotFoundError: If scoring_matrix_file is specified but doesn't exist.
    """
    if "scoring_matrix" in cfg and cfg["scoring_matrix"]:
        # Already inline
        return

    # Check for external file
    score_file = cfg.get("scoring_matrix_file")
    if not score_file:
        raise ValueError(
            "Config must include either 'scoring_matrix' or 'scoring_matrix_file'"
        )

    score_path = Path(score_file).expanduser().resolve()
    if not score_path.exists():
        raise FileNotFoundError(f"Scoring matrix file not found: {score_path}")

    # Load from YAML or Excel
    if score_path.suffix in {".yaml", ".yml"}:
        with open(score_path, encoding="utf-8") as f:
            score_data = yaml.safe_load(f)
        cfg["scoring_matrix"] = score_data.get("scoring_matrix", [])
    else:
        raise ValueError(
            f"Unsupported scoring matrix file format: {score_path.suffix}. Use .yaml or .yml"
        )
