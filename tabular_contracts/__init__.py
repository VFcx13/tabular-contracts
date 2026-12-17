"""Validate CSV files against explicit data contracts."""
from .core import ContractError, validate

__all__ = ["ContractError", "validate"]
