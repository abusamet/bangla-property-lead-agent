# SPDX-License-Identifier: MIT
"""Bangla/Banglish/English real-estate lead qualification agent engine."""

from .agent import LeadSession, qualify
from .extract import detect_language, extract_fields

__version__ = "0.1.0"
__all__ = ["LeadSession", "qualify", "detect_language", "extract_fields", "__version__"]
