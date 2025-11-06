"""Battery Flow Optimization Tool

A beginner-friendly package to optimize cross-region trade flows under supply/demand
constraints with score weighting. The tool uses linear programming to maximize
preference-weighted flows while respecting capacity limits and demand balance.

Typical usage:
    python -m battery_flow validate --config path/to/config.yaml
    python -m battery_flow run --config path/to/config.yaml

See README.md for detailed setup and usage instructions.
"""

__version__ = "0.1.0"
__all__ = ["main"]
