<p align="center">
  <img src="assets/banner.svg" alt="bangla-order-parser banner" width="100%">
</p>

<h1 align="center">bangla-order-parser</h1>

<p align="center">
  <strong>Turn messy Bangla, Banglish, and English Facebook-commerce order messages from Bangladesh into clean, structured JSON.</strong>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License"></a>
  <a href="https://github.com/abusamet/bangla-order-parser/actions/workflows/ci.yml"><img src="https://github.com/abusamet/bangla-order-parser/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-blue.svg" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/dependencies-none-brightgreen.svg" alt="No dependencies">
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs welcome"></a>
</p>

## Why This Exists

In Bangladesh, a huge share of online selling happens in Facebook Page inboxes
and Messenger threads. A typical order looks like this:

> amar nam Rahim Uddin, 2 ta lal shirt size XL, Mirpur house 5 road 2, cod, phone 01712345678, taratari lagbe

…or this, in Bangla script with Bangla digits:

> আমার নাম করিম উদ্দিন, দুইটা নীল পাঞ্জাবি সাইজ ৪২, ঢাকার বাইরে খুলনা, বিকাশে পেমেন্ট, ০১৮১২৩৪৫৬৭৮

Page admins re-type these into sheets by hand, and AI agents guess at them.
`bangla-order-parser` does the extraction deterministically: it understands
Bangla script, Banglish (Roman Bangla), and English mixed in one message,
validates Bangladeshi mobile numbers, scores how complete the order is, and
tells you exactly which questions to ask next — in both Banglish and Bangla.

It is **rule-based, with no machine learning and no network calls**.
Confidence values are documented heuristics, not probabilities. It never
invents a price, stock level, or delivery date: it only reports what the
customer wrote, and a human always confirms the order.

## Key Features

- **Trilingual input** — Bangla script, Banglish, and English in one message.
- **Validated BD mobile numbers** — `01[3-9]…`, `+8801…`, `8801…`, spaces,
  dashes, and Bangla digits (০-৯) normalized to ASCII; invalid operator
  prefixes (013–019 only) are rejected.
- **Quantity words** — `ekta/akta`, `duita`, `tinta`, `pachti`, দুইটা,
  `2 ta`, `২টা`, `x2`, `2 pcs`, `two pieces`.
- **Colours** — `lal`/লাল → `red`, `nil`/নীল → `blue`, `akashi` →
  `sky_blue`, plus black, white, yellow, green, pink, purple, orange, grey,
  brown, golden, silver, magenta, maroon, olive, cream, navy, teal.
- **Sizes** — `S/M/L/XL/XXL/XXXL`, `size 42`, সাইজ XL.
- **Payment methods** — cash on delivery / COD / ক্যাশ অন ডেলিভারি, bKash /
  বিকাশ, Nagad / নগদ, Rocket / রকেট, bank transfer, card.
- **Delivery zone & areas** — inside/outside Dhaka (ঢাকার ভিতরে / বাইরে),
  Dhaka areas (Mirpur, Uttara, Dhanmondi, Gulshan, Banani, Mohammadpur,
  Badda, Rampura, Jatrabari, Keraniganj, Savar) and major districts
  (Gazipur, Narayanganj, Chattogram, Khulna, Rajshahi, Sylhet, Barishal,
  Rangpur, Cumilla, Mymensingh, Cox's Bazar), with Bangla-script forms.
- **Amounts** — `850 tk`, `৳১,২০০`, `1200 টাকা` → integer BDT values.
- **Address hints** — text after `thikana:` / ঠিকানা: / `address:`, plus
  house/road/block/sector/flat patterns.
- **Completeness scoring** — a 0–100 score, a `missing_fields` list, and
  ready-to-send `next_questions` in Banglish and Bangla script.
- **Library + CLI** — import `parse_order`, or batch-parse a file of orders.
- **Zero dependencies** — Python 3.11+ standard library only.

## Architecture

<p align="center">
  <img src="assets/architecture.svg" alt="bangla-order-parser architecture" width="100%">
</p>

The message is digit-normalized, matched against explicit lexicons
(`lexicon.py`: colours, areas, quantity words, payment methods, urgency
markers) and pattern extractors (`parser.py`: phone, name, size, amount,
address), then scored for completeness. Every extraction carries the exact
text it matched, so results are auditable. The CLI (`cli.py`) is a thin
wrapper over the same `parse_order` function.

## Quick Start

This package is **not on PyPI yet** — install it from GitHub:

```bash
pip install git+https://github.com/abusamet/bangla-order-parser.git
```

Or from a local clone:

```bash
git clone https://github.com/abusamet/bangla-order-parser.git
cd bangla-order-parser
pip install -e .
```

### CLI

```bash
bangla-order-parser "amar nam Rahim Uddin, 2 ta lal shirt size XL, Mirpur house 5 road 2, cod, phone 01712345678"
bangla-order-parser --check "akta golapi saree lagbe, Uttara"
bangla-order-parser --file examples/sample_orders.txt --compact
echo "duita nil panjabi, Khulna, bkash, 01812345678" | bangla-order-parser
python -m bangla_order_parser --help
```

`--check` prints a human checklist (real output):

```text
$ bangla-order-parser --check "amar nam Rahim Uddin, 2 ta lal shirt size XL, Mirpur house 5 road 2, cod, phone 01712345678"
Order completeness: 100/100
  [x] Name: Rahim Uddin
  [x] Phone: 01712345678
  [x] Quantity: 2
  [x] Colours: red
  [x] Sizes: XL
  [x] Payment: cash_on_delivery
  [ ] Delivery zone: —
  [x] Areas: Mirpur
  [x] Address: house 5 road 2
  [ ] Amounts (BDT): —
Missing: none — ready for a human to confirm.
```

Batch input (`--file`) accepts one order per line, or JSONL lines with a
`text`, `message`, or `order` field. Default output is pretty JSON;
`--compact` emits one-line JSON. Exit code is 0 on a successful parse and
non-zero only for usage/IO errors. All sample names and numbers in this
repository are fictional.

### Library

```python
from bangla_order_parser import parse_order

result = parse_order("akta golapi saree lagbe, Uttara")
print(result["completeness_score"])   # 45
print(result["missing_fields"])       # ['name', 'phone', 'payment_method']
print(result["next_questions"]["banglish"][1])
# Delivery-r jonno apnar mobile number ta din please (01 diye shuru 11 digit).
```

Selected fields of that result (real output):

```json
{
  "quantity": {"value": 1, "matched": "akta", "confidence": 0.85},
  "colours": [{"value": "pink", "matched": "golapi", "confidence": 0.9}],
  "areas": [{"value": "Uttara", "matched": "uttara", "confidence": 0.9}],
  "completeness_score": 45,
  "missing_fields": ["name", "phone", "payment_method"]
}
```

## What It Extracts

| Field | Examples understood | Output |
|---|---|---|
| `name` | `amar nam X`, আমার নাম X, `name: X` | `{value, confidence}` |
| `phone` / `phones` | `01712345678`, `+8801912345678`, ০১৮১২৩৪৫৬৭৮, `01712-345678` | local + international + operator prefix |
| `quantity` | `2 ta`, ২টা, `duita`, দুইটা, `x3`, `5 pcs` | `{value, matched, confidence}` |
| `colours` | `lal`, লাল, `akashi`, `sky blue` | canonical colour slugs |
| `sizes` | `size XL`, সাইজ ৪২, `M size` | size strings |
| `payment_method` | `cod`, বিকাশ, `nagad`, bank transfer | canonical method slug |
| `delivery_zone` | `dhakar bhitore`, ঢাকার বাইরে | `inside_dhaka` / `outside_dhaka` |
| `areas` | Mirpur, মিরপুর, Chattogram, চট্টগ্রাম | canonical area names |
| `amounts_bdt` | `850 tk`, ৳১,২০০ | integer BDT values |
| `address_hint` | `thikana: House 5, Road 2`, `block C` | address text |
| `urgency` | `urgent`, `taratarai`, আজকেই, কালকে | `is_urgent` + markers |
| `completeness_score` | — | 0–100 (phone 30; name, quantity, colour-or-size, address 15 each; payment 10) |
| `missing_fields` | — | subset of name, phone, quantity, colour_or_size, address, payment_method |
| `next_questions` | — | questions for missing fields only, in Banglish and Bangla |

Notes on scoring: `colour_or_size` counts as present when either a colour or
a size was found, and `address` counts as present when an address hint or a
known area was found. Empty or gibberish input returns the same schema with
score 0 instead of crashing.

## Agentic Prompts & Automation

The [`prompts/`](prompts/) directory ships a ready-to-use pack for AI page
admins and automation builders:

- [`prompts/system_agent.md`](prompts/system_agent.md) — system prompt for a
  Facebook page order agent driven by parser output: mirror the customer's
  language, ask only for missing fields, never invent price/stock/delivery
  dates, and require human confirmation before an order is confirmed.
- [`prompts/automation_workflow.md`](prompts/automation_workflow.md) —
  Messenger → parse → missing-field questions → human confirm → sheet/CRM
  pipeline, with statuses and privacy notes.
- [`prompts/reply_templates.md`](prompts/reply_templates.md) — Bangla and
  Banglish reply templates for every missing field, plus a confirmation
  summary template.

See [`examples/sample_orders.txt`](examples/sample_orders.txt) for sample
orders and [`examples/demo.py`](examples/demo.py) for a runnable demo.

## Roadmap

- More area/district coverage (upazila level) and spelling variants.
- Product-name hint extraction against a shop-supplied catalog list.
- Multi-item orders (per-item colour/size/quantity grouping).
- Optional MCP server wrapper so AI agents can call the parser as a tool.
- PyPI release once the API settles.

## Contributing

Issues and pull requests are welcome — especially new Banglish spellings,
areas, and real-world message shapes (with fictional phone numbers, please).
See [CONTRIBUTING.md](CONTRIBUTING.md). Run the tests with:

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

## License

MIT © 2026 Abu Samet Ibna Haque. See [LICENSE](LICENSE).
