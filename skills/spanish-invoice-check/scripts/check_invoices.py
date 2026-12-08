#!/usr/bin/env python3
"""Check Spanish invoices before they go to the accountant (gestoría).

Input: a CSV or JSON file with one invoice per row. Columns (all optional except where noted):
  file, issuer, nif, number, date (YYYY-MM-DD), base, vat_rate, vat_amount, withholding, total

Checks, with no AI and no network:
  - Spanish tax ID (NIF, NIE or CIF) check digit
  - VAT amount = base x rate (tolerance 0.02)
  - total = base + VAT - withholding (tolerance 0.02)
  - duplicates (same tax ID and invoice number)
  - missing key fields, dates in the future, unusual VAT rates

Output: a Markdown report on stdout. With --csv OUT, also a CSV for the accountant
with a status column and the quarter of each invoice.

Exit code: 0 when every invoice is OK or only has warnings, 1 when any invoice has errors.
"""
import argparse
import csv
import datetime as dt
import json
import re
import sys

NIF_LETTERS = "TRWAGMYFPDXBNJZSQVHLCKE"
TOLERANCE = 0.02
COMMON_VAT_RATES = {0.0, 4.0, 10.0, 21.0}
REQUIRED = ("nif", "number", "date", "base", "total")


def normalize_id(raw):
    return re.sub(r"[^0-9A-Z]", "", (raw or "").upper())


def valid_tax_id(raw):
    """True when raw is a NIF (DNI), NIE or CIF with a correct check character."""
    tid = normalize_id(raw)
    if re.fullmatch(r"\d{8}[A-Z]", tid):
        return NIF_LETTERS[int(tid[:8]) % 23] == tid[8]
    if re.fullmatch(r"[XYZ]\d{7}[A-Z]", tid):
        return NIF_LETTERS[int(str("XYZ".index(tid[0])) + tid[1:8]) % 23] == tid[8]
    if re.fullmatch(r"[A-HJNPQRSUVW]\d{7}[0-9A-J]", tid):
        d = [int(x) for x in tid[1:8]]
        even = d[1] + d[3] + d[5]
        odd = sum((x * 2) // 10 + (x * 2) % 10 for x in (d[0], d[2], d[4], d[6]))
        c = (10 - (even + odd) % 10) % 10
        letter = "JABCDEFGHI"[c]
        if tid[0] in "PQRSNW":
            return tid[8] == letter
        if tid[0] in "ABEH":
            return tid[8] == str(c)
        return tid[8] in (str(c), letter)
    return False


def to_number(value):
    """Accept 1234.56, 1.234,56, 1,234.56 or 1234,56. Empty means None."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip().replace("€", "").replace(" ", "")
    if not s:
        return None
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    return round(float(s), 2)


def close(a, b):
    return abs(a - b) <= TOLERANCE


def quarter(date):
    try:
        d = dt.date.fromisoformat(date)
    except (TypeError, ValueError):
        return ""
    return f"{d.year}-Q{(d.month - 1) // 3 + 1}"


def check(rows, today=None):
    today = today or dt.date.today().isoformat()
    seen = {}
    results = []
    for i, row in enumerate(rows, 1):
        inv = {k: (row.get(k) if row.get(k) not in ("", None) else None) for k in
               ("file", "issuer", "nif", "number", "date", "base", "vat_rate", "vat_amount", "withholding", "total")}
        inv["file"] = inv["file"] or f"row {i}"
        for k in ("base", "vat_rate", "vat_amount", "withholding", "total"):
            inv[k] = to_number(inv[k])
        errors, warnings = [], []

        missing = [k for k in REQUIRED if inv[k] is None]
        if missing:
            warnings.append("missing " + ", ".join(missing))
        if inv["nif"] and not valid_tax_id(inv["nif"]):
            errors.append(f"tax ID {inv['nif']} has a wrong check digit or format")
        if inv["vat_rate"] is not None and inv["vat_rate"] not in COMMON_VAT_RATES:
            warnings.append(f"unusual VAT rate {inv['vat_rate']:g}% (common: 21, 10, 4, 0)")
        if None not in (inv["base"], inv["vat_rate"], inv["vat_amount"]):
            expected = round(inv["base"] * inv["vat_rate"] / 100, 2)
            if not close(expected, inv["vat_amount"]):
                errors.append(f"VAT should be {expected:.2f}, invoice says {inv['vat_amount']:.2f}")
        if None not in (inv["base"], inv["total"]):
            expected = round(inv["base"] + (inv["vat_amount"] or 0) - (inv["withholding"] or 0), 2)
            if not close(expected, inv["total"]):
                errors.append(f"total should be {expected:.2f}, invoice says {inv['total']:.2f}")
        if inv["date"] and inv["date"] > today:
            warnings.append("date is in the future")
        if inv["nif"] and inv["number"]:
            key = (normalize_id(inv["nif"]), str(inv["number"]).strip().upper())
            if key in seen:
                errors.append(f"duplicate of {seen[key]}")
            else:
                seen[key] = inv["file"]

        inv["quarter"] = quarter(inv["date"])
        inv["status"] = "error" if errors else "warning" if warnings else "ok"
        inv["notes"] = "; ".join(errors + warnings)
        results.append(inv)
    return results


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        if path.lower().endswith(".json"):
            data = json.load(fh)
            return data if isinstance(data, list) else data.get("invoices", [])
        return list(csv.DictReader(fh))


def report(results):
    counts = {s: sum(r["status"] == s for r in results) for s in ("ok", "warning", "error")}
    out = [f"# Invoice check: {len(results)} invoices",
           f"OK: {counts['ok']} · Warnings: {counts['warning']} · Errors: {counts['error']}", "",
           "| File | Issuer | Tax ID | Number | Date | Total | Status | Notes |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in results:
        total = f"{r['total']:.2f}" if r["total"] is not None else ""
        cells = [r["file"], r["issuer"] or "", r["nif"] or "", r["number"] or "", r["date"] or "", total,
                 r["status"], r["notes"]]
        out.append("| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |")
    by_q = {}
    for r in results:
        if r["quarter"] and r["status"] != "error":
            q = by_q.setdefault(r["quarter"], [0.0, 0.0, 0.0])
            q[0] += r["base"] or 0
            q[1] += r["vat_amount"] or 0
            q[2] += r["total"] or 0
    if by_q:
        out += ["", "## Quarterly summary (invoices without errors)", "",
                "| Quarter | Base | VAT | Total |", "| --- | --- | --- | --- |"]
        out += [f"| {q} | {v[0]:.2f} | {v[1]:.2f} | {v[2]:.2f} |" for q, v in sorted(by_q.items())]
    return "\n".join(out)


def write_csv(results, path):
    cols = ["file", "issuer", "nif", "number", "date", "quarter", "base", "vat_rate", "vat_amount",
            "withholding", "total", "status", "notes"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter=";")
        w.writeheader()
        for r in results:
            w.writerow({c: r.get(c) if r.get(c) is not None else "" for c in cols})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("invoices", help="CSV or JSON file with one invoice per row")
    ap.add_argument("--csv", help="also write a semicolon CSV for the accountant (opens in Spanish Excel)")
    args = ap.parse_args(argv)
    results = check(load(args.invoices))
    print(report(results))
    if args.csv:
        write_csv(results, args.csv)
    return 1 if any(r["status"] == "error" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
