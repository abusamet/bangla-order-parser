# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-18

### Added

- Initial release: rule-based parser for Bangla script, Banglish, and English
  Facebook-commerce order messages from Bangladesh.
- Extraction of name hint, validated BD mobile numbers (including Bangla
  digits and +880 forms), quantity (digits and words), colours, sizes,
  payment method, inside/outside-Dhaka delivery zone, known areas/districts,
  BDT amounts, address hints, and urgency markers.
- Completeness score (0-100), missing-field list, and next questions in
  Banglish and Bangla script.
- CLI (`bangla-order-parser` / `python -m bangla_order_parser`) with text,
  stdin, and batch file / JSONL input, plus `--compact` and `--check` views.
- Agentic prompt pack in `prompts/` and sample orders in `examples/`.
