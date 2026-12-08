"""Simple & compound interest calculator (monthly / yearly basis)."""
from importlib.metadata import PackageNotFoundError, version as _version

from .main import (add_months, calculate_months_and_days, calculate_schedule,
                   interest_up_to, run_interactive)

try:
    __version__ = _version("interest-calculator")
except PackageNotFoundError:  # running from a source checkout, not installed
    __version__ = "0.0.0"

__all__ = ["add_months", "calculate_months_and_days", "calculate_schedule",
           "interest_up_to", "run_interactive"]
