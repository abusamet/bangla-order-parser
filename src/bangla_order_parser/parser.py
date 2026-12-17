# SPDX-License-Identifier: MIT
"""Rule-based parser for Bangla / Banglish / English order messages.

No machine learning is involved: every extraction is an explicit pattern or
lexicon lookup, and every confidence value is a documented heuristic, not a
probability. The parser never invents price, stock, or delivery dates — it
only reports what the customer actually wrote, plus which fields are missing.
"""

from __future__ import annotations

import re
from typing import Any

from .lexicon import (
    AMBIGUOUS_QUANTITY_WORDS,
    AREAS,
    BANGLA_DIGITS,
    COLOURS,
    COMPLETENESS_WEIGHTS,
    INSIDE_DHAKA,
    NEXT_QUESTIONS,
    OUTSIDE_DHAKA,
    PAYMENT_METHODS,
    QUANTITY_WORDS,
    URGENCY_MARKERS,
)

__all__ = ["parse_order", "normalize_digits"]

_LATIN = re.compile(r"[A-Za-z]")
_BANGLA = re.compile(r"[\u0980-\u09FF]")


def normalize_digits(text: str) -> str:
    """Convert Bangla digits (০-৯) to ASCII digits."""
    return text.translate(BANGLA_DIGITS)


def _contains(haystack_lower: str, alias: str) -> bool:
    """Word-boundary match for Latin aliases, substring for Bangla script."""
    if _BANGLA.search(alias):
        return alias in haystack_lower
    return re.search(r"(?<![a-z])" + re.escape(alias) + r"(?![a-z])", haystack_lower) is not None


def _find_aliases(text_lower: str, mapping: dict[str, tuple[str, ...]]) -> list[dict[str, Any]]:
    """Return canonical matches, longest alias first, de-duplicated."""
    pairs = [(alias, canon) for canon, aliases in mapping.items() for alias in aliases]
    pairs.sort(key=lambda p: len(p[0]), reverse=True)
    found: list[dict[str, Any]] = []
    seen: set[str] = set()
    claimed: list[tuple[int, int]] = []
    for alias, canon in pairs:
        if canon in seen:
            continue
        if _BANGLA.search(alias):
            idx = text_lower.find(alias)
            span = (idx, idx + len(alias)) if idx >= 0 else None
        else:
            m = re.search(r"(?<![a-z])" + re.escape(alias) + r"(?![a-z])", text_lower)
            span = m.span() if m else None
        if span is None:
            continue
        if any(span[0] < end and start < span[1] for start, end in claimed):
            continue  # e.g. "sky blue" already claimed the "blue" span
        claimed.append(span)
        seen.add(canon)
        found.append({"value": canon, "matched": alias, "confidence": 0.9, "_pos": span[0]})
    found.sort(key=lambda item: item["_pos"])
    for item in found:
        del item["_pos"]
    return found


# ---------------------------------------------------------------- phones
_PHONE_RE = re.compile(r"(?<!\d)(?:\+?880|0)[\s\-]?1[3-9](?:[\s\-]?\d){8}(?!\d)")


def _extract_phones(normalized: str) -> list[dict[str, Any]]:
    phones: list[dict[str, Any]] = []
    seen: set[str] = set()
    for match in _PHONE_RE.finditer(normalized):
        digits = re.sub(r"\D", "", match.group(0))
        if digits.startswith("880"):
            digits = "0" + digits[3:]
        if len(digits) != 11 or digits[:2] != "01" or digits[2] not in "3456789":
            continue
        if digits in seen:
            continue
        seen.add(digits)
        phones.append(
            {
                "value": digits,
                "international": "+880" + digits[1:],
                "operator_prefix": digits[:3],
                "matched": match.group(0).strip(),
                "confidence": 0.98,
            }
        )
    return phones


# ---------------------------------------------------------------- name
_NAME_STOP = {
    "phone", "mobile", "number", "thikana", "address", "size", "colour",
    "color", "cod", "bkash", "nagad", "dhaka", "mirpur", "uttara",
}
_NAME_PATTERNS = (
    re.compile(r"(?:amar\s+nam|my\s+name\s+is|name)\s*[:\-]?\s+([A-Za-z][A-Za-z .']{1,40})", re.I),
    re.compile(r"(?:আমার\s+নাম|নাম)\s*[:\-]?\s*([\u0980-\u09FF][\u0980-\u09FF .]{1,40})"),
)


def _extract_name(text: str) -> dict[str, Any] | None:
    for pattern in _NAME_PATTERNS:
        match = pattern.search(text)
        if not match:
            continue
        words: list[str] = []
        for word in re.split(r"[\s,;|/]+", match.group(1).strip()):
            clean = word.strip(".")
            if not clean or clean.lower() in _NAME_STOP or any(ch.isdigit() for ch in clean):
                break
            words.append(clean)
            if len(words) == 4:
                break
        if words:
            return {"value": " ".join(words), "confidence": 0.8}
    return None


# ---------------------------------------------------------------- quantity
_QTY_DIGIT_RE = re.compile(
    r"(?<!\d)(\d{1,3})\s*(?:ta|ti|pcs|pc|pieces?|টা|টি)(?![a-z])", re.I
)
_QTY_X_RE = re.compile(r"(?<![a-z0-9])x\s*(\d{1,3})(?!\d)", re.I)
_QTY_LABEL_RE = re.compile(
    r"(?:quantity|qty|poriman|পরিমাণ)\s*[:\-]?\s*(\d{1,3})(?!\d)", re.I
)


def _extract_quantity(normalized: str, lower: str) -> dict[str, Any] | None:
    for pattern, confidence in ((_QTY_LABEL_RE, 0.95), (_QTY_DIGIT_RE, 0.95), (_QTY_X_RE, 0.9)):
        match = pattern.search(normalized)
        if match:
            return {"value": int(match.group(1)), "matched": match.group(0).strip(),
                    "confidence": confidence}
    # Counted word forms first (ekta, duita, দুইটা, "two pieces", ...).
    for word in sorted(QUANTITY_WORDS, key=len, reverse=True):
        if word in AMBIGUOUS_QUANTITY_WORDS:
            continue
        if _contains(lower, word):
            # English bare words need a counted noun nearby to avoid noise.
            if word.isascii() and word in {"one", "two", "three", "four", "five",
                                            "six", "seven", "eight", "nine", "ten"}:
                if not re.search(r"(?<![a-z])" + word + r"\s+(?:pcs|pc|pieces?|ta|ti)(?![a-z])", lower):
                    continue
            return {"value": QUANTITY_WORDS[word], "matched": word, "confidence": 0.85}
    return None


# ---------------------------------------------------------------- sizes
_SIZE_LABEL_RE = re.compile(
    r"(?:size|সাইজ)\s*[:\-]?\s*(XXXL|XXL|XL|L|M|S|\d{2,3})(?![a-z0-9])", re.I
)
_SIZE_STANDALONE_RE = re.compile(r"(?<![A-Za-z])(XXXL|XXL|XL)(?![A-Za-z])")
_SIZE_SUFFIX_RE = re.compile(r"(?<![A-Za-z])(XXXL|XXL|XL|L|M|S)\s+size(?![a-z])", re.I)


def _extract_sizes(normalized: str) -> list[dict[str, Any]]:
    sizes: list[dict[str, Any]] = []
    seen: set[str] = set()
    for pattern, confidence in ((_SIZE_LABEL_RE, 0.95), (_SIZE_SUFFIX_RE, 0.9),
                                (_SIZE_STANDALONE_RE, 0.85)):
        for match in pattern.finditer(normalized):
            value = match.group(1).upper()
            if value not in seen:
                seen.add(value)
                sizes.append({"value": value, "matched": match.group(0).strip(),
                              "confidence": confidence})
    return sizes


# ---------------------------------------------------------------- amounts
_AMOUNT_PATTERNS = (
    re.compile(r"৳\s*([\d,]+)"),
    re.compile(r"(?<![\d,])([\d,]{2,})\s*(?:tk|taka|টাকা)(?![a-z])", re.I),
    re.compile(r"(?<![a-z])(?:tk|taka)\s*[:\-]?\s*([\d,]{2,})(?![\d,])", re.I),
)


def _extract_amounts(normalized: str) -> list[dict[str, Any]]:
    amounts: list[dict[str, Any]] = []
    seen: set[int] = set()
    for pattern in _AMOUNT_PATTERNS:
        for match in pattern.finditer(normalized):
            value = int(match.group(1).replace(",", ""))
            if value not in seen:
                seen.add(value)
                amounts.append({"value_bdt": value, "matched": match.group(0).strip(),
                                "confidence": 0.9})
    return amounts


# ---------------------------------------------------------------- address
_ADDRESS_LABEL_RE = re.compile(
    r"(?:thikana|address|ঠিকানা)\s*[:\-]\s*([^\n;|]{3,120})", re.I
)
_ADDRESS_PART_RE = re.compile(
    r"((?:house|basha|বাসা|flat|ফ্ল্যাট|road|রোড|block|ব্লক|sector|সেক্টর)"
    r"\s*(?:no\.?|নং)?\s*[:\-]?\s*[A-Za-z0-9\-/]+"
    r"(?:[\s,]+(?:house|basha|বাসা|flat|ফ্ল্যাট|road|রোড|block|ব্লক|sector|সেক্টর)"
    r"\s*(?:no\.?|নং)?\s*[:\-]?\s*[A-Za-z0-9\-/]+)*)",
    re.I,
)


def _extract_address(text: str, normalized: str) -> dict[str, Any] | None:
    match = _ADDRESS_LABEL_RE.search(text)
    if match:
        value = match.group(1).strip(" ,.")
        # Trim a trailing phone number from the captured address, if present.
        value = _PHONE_RE.sub("", normalize_digits(value)).strip(" ,.-")
        if len(value) >= 3:
            return {"value": value, "confidence": 0.85}
    match = _ADDRESS_PART_RE.search(normalized)
    if match:
        return {"value": match.group(1).strip(" ,."), "confidence": 0.7}
    return None


# ---------------------------------------------------------------- main entry
def parse_order(text: str) -> dict[str, Any]:
    """Parse one order message into a JSON-serializable dict.

    The result always has the same keys, even for empty or gibberish input.
    ``missing_fields`` is drawn from: name, phone, quantity, colour_or_size
    (missing only when neither a colour nor a size was found), address,
    payment_method. ``completeness_score`` weights those fields to 100
    (phone 30, name/quantity/colour_or_size/address 15 each, payment 10).
    """
    if not isinstance(text, str):
        raise TypeError("parse_order() expects a string")
    normalized = normalize_digits(text)
    lower = normalized.lower()

    name = _extract_name(text)
    phones = _extract_phones(normalized)
    quantity = _extract_quantity(normalized, lower)
    colours = _find_aliases(lower, COLOURS)
    sizes = _extract_sizes(normalized)
    payments = _find_aliases(lower, PAYMENT_METHODS)
    payment = payments[0] if payments else None

    if any(_contains(lower, alias) for alias in OUTSIDE_DHAKA):
        delivery_zone: dict[str, Any] | None = {"value": "outside_dhaka", "confidence": 0.95}
    elif any(_contains(lower, alias) for alias in INSIDE_DHAKA):
        delivery_zone = {"value": "inside_dhaka", "confidence": 0.95}
    else:
        delivery_zone = None

    areas = [
        {"value": item["value"], "matched": item["matched"], "confidence": 0.9}
        for item in _find_aliases(lower, AREAS)
    ]
    # "Dhaka" alone is noise when a specific Dhaka area was also found.
    if len(areas) > 1:
        areas = [a for a in areas if a["value"] != "Dhaka"] or areas

    amounts = _extract_amounts(normalized)
    address = _extract_address(text, normalized)

    urgency_hits = _find_aliases(lower, URGENCY_MARKERS)
    urgency = {
        "is_urgent": any(h["value"] in {"urgent", "quickly", "today"} for h in urgency_hits),
        "markers": [h["value"] for h in urgency_hits],
    }

    present = {
        "name": name is not None,
        "phone": bool(phones),
        "quantity": quantity is not None,
        "colour_or_size": bool(colours or sizes),
        "address": address is not None or bool(areas),
        "payment_method": payment is not None,
    }
    missing = [field for field, ok in present.items() if not ok]
    score = sum(COMPLETENESS_WEIGHTS[f] for f, ok in present.items() if ok)

    scripts = []
    if _BANGLA.search(text):
        scripts.append("bangla")
    if _LATIN.search(text):
        scripts.append("latin")

    return {
        "input_text": text,
        "scripts_detected": scripts,
        "name": name,
        "phone": phones[0] if phones else None,
        "phones": phones,
        "quantity": quantity,
        "colours": colours,
        "sizes": sizes,
        "payment_method": payment,
        "delivery_zone": delivery_zone,
        "areas": areas,
        "amounts_bdt": amounts,
        "address_hint": address,
        "urgency": urgency,
        "completeness_score": score,
        "missing_fields": missing,
        "next_questions": {
            "banglish": [NEXT_QUESTIONS[f][0] for f in missing],
            "bangla": [NEXT_QUESTIONS[f][1] for f in missing],
        },
    }
