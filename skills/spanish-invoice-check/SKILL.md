---
name: spanish-invoice-check
description: Check Spanish supplier invoices before sending them to the accountant (gestoría). Validates NIF/NIE/CIF check digits, VAT (IVA) maths, totals with IRPF withholding, duplicates and dates, then builds a quarterly summary and a CSV for Excel. Use when the user shares invoices (PDF, images or a table) and asks to review, validate or prepare them for their gestoría or tax quarter.
---

# Spanish invoice check

Small businesses in Spain send their invoices to a gestoría every quarter. Errors there cost money and time: a wrong
NIF, VAT that does not add up, or the same invoice twice. This skill finds them before the invoices leave.

The checks are deterministic. The model only reads the invoices; the script does the maths.

## Steps

1. **Collect the fields.** For each invoice, extract these into a CSV or JSON file (one row per invoice):
   `file, issuer, nif, number, date, base, vat_rate, vat_amount, withholding, total`
   - `nif` is the **issuer's** tax ID, not the customer's.
   - `date` as `YYYY-MM-DD`. Amounts as they appear (`1.234,56` and `1234.56` both work).
   - `withholding` is the IRPF retention amount, if any. Leave empty when there is none.
   - Leave a field empty when it is not on the invoice. Never guess a value.
   - One invoice with several VAT rates: one row per rate, same `file` and `number` with a suffix (`F-12/21`, `F-12/10`).
2. **Run the checker:**
   ```bash
   python3 scripts/check_invoices.py invoices.csv --csv for-gestoria.csv
   ```
   Exit code 1 means at least one invoice has errors.
3. **Report to the user** in their language:
   - Count of OK, warnings and errors first.
   - Each error with the file and what to ask the supplier for (a corrected invoice, *factura rectificativa*).
   - The quarterly summary.
   - Attach the CSV. It uses `;` so Spanish Excel opens it in columns.

## What it checks

| Check | Level | Rule |
| --- | --- | --- |
| Tax ID | error | NIF (DNI), NIE or CIF check character |
| VAT | error | `base × rate = VAT`, tolerance 0.02 € |
| Total | error | `base + VAT − withholding = total`, tolerance 0.02 € |
| Duplicate | error | Same tax ID and invoice number twice |
| Missing fields | warning | tax ID, number, date, base or total |
| VAT rate | warning | Not 21, 10, 4 or 0 % |
| Date | warning | In the future |

## Limits

- It does not decide if a VAT rate is the right one for the product, or if an invoice is deductible. That is for the
  gestoría. Say so when the user asks.
- It does not check that a tax ID exists in the AEAT census, only that it is well formed.
- Equivalence surcharge (*recargo de equivalencia*) and multi-currency invoices are not handled; flag them for review.
- Invoices contain personal data. Keep them local and do not paste them into other services.

Live demo of the same rules in the browser: https://tofusito.github.io/spanish-invoice-checker/
