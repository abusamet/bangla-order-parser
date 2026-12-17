# Contributing

Thanks for helping improve bangla-order-parser.

## Setup

```bash
git clone https://github.com/abusamet/bangla-order-parser.git
cd bangla-order-parser
python -m pip install -e .
```

No third-party dependencies are needed; Python 3.11+ is enough.

## Before you open a pull request

1. Add or update tests in `tests/` for every behaviour change. Use fictional
   names and phone numbers in tests and examples — never real customer data.
2. Run the full suite: `PYTHONPATH=src python -m unittest discover -s tests`
3. Keep the parser deterministic and standard-library only. New lexicon
   entries (colours, areas, spellings) are very welcome — add them to
   `src/bangla_order_parser/lexicon.py` with a test.
4. Update `CHANGELOG.md` under an "Unreleased" heading.

## Reporting bugs

Include the exact input message (with any real phone number replaced by a
fictional one like 01712345678), the output you got, and the output you
expected.
