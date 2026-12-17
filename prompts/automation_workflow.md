# Automation Workflow — Messenger to Confirmed Order

A practical, human-in-the-loop pipeline built around `bangla-order-parser`.
No step auto-confirms an order; a person always gives the final yes.

## Flow

```text
Messenger / Page inbox message
        |
        v
bangla-order-parser  (library call, or CLI --file for batches)
        |
        v
completeness_score + missing_fields
        |
   +----+-----------------------------+
   | missing fields                   | complete (score 100)
   v                                  v
Reply with next_questions      Send order summary to customer
(Banglish or Bangla,           + notify human admin
 max 2 questions, phone first)        |
   |                                  v
   +--> wait for customer reply   Human confirms price/stock/delivery
        and re-parse the thread        |
                                       v
                              Append row to sheet / CRM
```

## Implementation notes

1. **Ingest.** On each new Messenger message, run
   `parse_order(message_text)`. For a backlog export, save one message per
   line (or JSONL with a `text` field) and run
   `bangla-order-parser --file orders.txt --compact`.
2. **Accumulate across messages.** Customers rarely send everything at
   once. Keep the latest non-empty value per field for the conversation and
   re-parse each new message; merge before deciding what is missing.
3. **Ask, don't assume.** Use `next_questions.banglish` or
   `next_questions.bangla` depending on `scripts_detected`. Never invent
   price, stock, or delivery dates to fill silence.
4. **Human confirmation.** At score 100, show the admin a checklist
   (`--check` output format works well) and let them confirm price and
   availability with the customer.
5. **Record.** Write one row per confirmed order: timestamp, name, phone
   (international format), quantity, colour, size, area, address hint,
   payment method, amount mentioned, completeness score, raw message.
   Keeping the raw message makes every extraction auditable.
6. **Privacy.** Phone numbers are personal data. Store them only in your
   order system, restrict access, and never paste real customer messages
   into public issues or prompts.

## Suggested statuses

`new` → `waiting_info` (missing fields) → `ready_for_review` (score 100) →
`confirmed` (human) → `delivered` / `cancelled`.
