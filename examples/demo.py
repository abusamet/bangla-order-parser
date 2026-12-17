#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Runnable demo: parse a few sample orders and print a checklist.

Run from the repository root after installing, or with:
    PYTHONPATH=src python3 examples/demo.py
All names and phone numbers below are fictional samples.
"""

import json

from bangla_order_parser import parse_order
from bangla_order_parser.cli import format_check

SAMPLES = [
    "amar nam Rahim Uddin, 2 ta lal shirt size XL, Mirpur house 5 road 2, "
    "cod, phone 01712345678, taratari lagbe",
    "আমার নাম করিম উদ্দিন, দুইটা নীল পাঞ্জাবি সাইজ ৪২, ঢাকার বাইরে খুলনা, "
    "বিকাশে পেমেন্ট, ০১৮১২৩৪৫৬৭৮",
    "akta golapi saree lagbe, Uttara",
]

if __name__ == "__main__":
    for sample in SAMPLES:
        result = parse_order(sample)
        print("=" * 60)
        print(sample)
        print(format_check(result))
    print("=" * 60)
    print("Full JSON for the first sample:")
    print(json.dumps(parse_order(SAMPLES[0]), ensure_ascii=False, indent=2))
