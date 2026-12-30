"""Structured comparison of technical and scientific claims."""
from .align import LABELS, Verdict, align
from .claim import Claim
from .quantity import Quantity, quantities
__version__ = "0.3.0"
__all__ = ["LABELS", "Verdict", "align", "Claim", "Quantity", "quantities"]
