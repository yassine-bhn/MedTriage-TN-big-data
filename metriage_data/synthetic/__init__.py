"""Synthetic data. NO real patient data; seeded; schema-bound."""

from .syn01 import generate_syn01
from .syn02 import generate_syn02

__all__ = ["generate_syn01", "generate_syn02"]
