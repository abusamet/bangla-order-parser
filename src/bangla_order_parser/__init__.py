# SPDX-License-Identifier: MIT
"""bangla-order-parser: Bangla/Banglish/English order messages to JSON.

Author: Abu Samet Ibna Haque
"""

from .parser import normalize_digits, parse_order

__version__ = "0.1.0"
__author__ = "Abu Samet Ibna Haque"
__all__ = ["parse_order", "normalize_digits", "__version__", "__author__"]
