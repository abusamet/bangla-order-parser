# SPDX-License-Identifier: MIT
"""Command-line interface for bangla-order-parser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from . import __version__
from .parser import parse_order

__all__ = ["main", "format_check"]


def _read_batch(path: str) -> list[str]:
    """Read one order per line; JSONL lines may carry text/message/order."""
    orders: list[str] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("{"):
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                orders.append(line)
                continue
            if isinstance(record, dict):
                for key in ("text", "message", "order"):
                    if isinstance(record.get(key), str):
                        orders.append(record[key])
                        break
                else:
                    orders.append(line)
            else:
                orders.append(line)
        else:
            orders.append(line)
    return orders


def format_check(result: dict[str, Any]) -> str:
    """Human checklist view of one parsed order."""
    def show(label: str, value: Any) -> str:
        return f"  [{'x' if value else ' '}] {label}: {value if value else '—'}"

    lines = [
        f"Order completeness: {result['completeness_score']}/100",
        show("Name", result["name"]["value"] if result["name"] else None),
        show("Phone", result["phone"]["value"] if result["phone"] else None),
        show("Quantity", result["quantity"]["value"] if result["quantity"] else None),
        show("Colours", ", ".join(c["value"] for c in result["colours"]) or None),
        show("Sizes", ", ".join(s["value"] for s in result["sizes"]) or None),
        show("Payment", result["payment_method"]["value"] if result["payment_method"] else None),
        show("Delivery zone",
             result["delivery_zone"]["value"] if result["delivery_zone"] else None),
        show("Areas", ", ".join(a["value"] for a in result["areas"]) or None),
        show("Address", result["address_hint"]["value"] if result["address_hint"] else None),
        show("Amounts (BDT)",
             ", ".join(str(a["value_bdt"]) for a in result["amounts_bdt"]) or None),
    ]
    if result["missing_fields"]:
        lines.append("Missing: " + ", ".join(result["missing_fields"]))
        lines.append("Ask next (Banglish):")
        lines += [f"  - {q}" for q in result["next_questions"]["banglish"]]
        lines.append("Ask next (Bangla):")
        lines += [f"  - {q}" for q in result["next_questions"]["bangla"]]
    else:
        lines.append("Missing: none — ready for a human to confirm.")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bangla-order-parser",
        description="Parse Bangla / Banglish / English Facebook-commerce order "
                    "messages from Bangladesh into structured JSON.",
    )
    parser.add_argument("text", nargs="*", help="order message text (or pipe via stdin)")
    parser.add_argument("--file", metavar="PATH",
                        help="file with one order per line, or JSONL with text/message/order")
    parser.add_argument("--json", action="store_true",
                        help="pretty JSON output (the default)")
    parser.add_argument("--compact", action="store_true", help="compact one-line JSON")
    parser.add_argument("--check", action="store_true",
                        help="human checklist with missing-field questions")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point. Returns 0 on a successful parse, 2 on usage/IO errors."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.compact and args.check:
        parser.error("--compact and --check cannot be combined")

    try:
        if args.file:
            texts = _read_batch(args.file)
            batch = True
        elif args.text:
            texts = [" ".join(args.text)]
            batch = False
        elif not sys.stdin.isatty():
            stdin_text = sys.stdin.read().strip()
            texts = [stdin_text] if stdin_text else []
            batch = False
        else:
            parser.print_help(sys.stderr)
            return 2
    except OSError as exc:
        print(f"error: cannot read input: {exc}", file=sys.stderr)
        return 2

    if not texts:
        print("error: no order text provided", file=sys.stderr)
        return 2

    results = [parse_order(text) for text in texts]
    if args.check:
        print("\n\n".join(format_check(r) for r in results))
    elif args.compact:
        payload = results if batch else results[0]
        print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    else:
        payload = results if batch else results[0]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
