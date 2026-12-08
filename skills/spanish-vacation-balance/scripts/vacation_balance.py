#!/usr/bin/env python3
"""Paid-holiday balance for an employee in Spain, prorated from the start date.

Usage:
    python3 vacation_balance.py --annual 23 --unit working --year 2026 --start 2026-03-01 \
        --taken 5 --pending 2 [--as-of 2026-09-30] [--json]

The company policy (contract, collective agreement) sets --annual. The law is only the floor:
30 calendar days a year (art. 38 Estatuto de los Trabajadores), roughly 22 working days on a Monday-to-Friday
week (about 26 on a six-day week).
"""
import argparse
import datetime as dt
import json
import sys

LEGAL_FLOOR = {"calendar": 30, "working": 22}


def days_in_year(year):
    return (dt.date(year + 1, 1, 1) - dt.date(year, 1, 1)).days


def employed_days(year, start, end):
    """Days employed inside `year`, counting both ends."""
    first = max(dt.date(year, 1, 1), start or dt.date(year, 1, 1))
    last = min(dt.date(year, 12, 31), end or dt.date(year, 12, 31))
    return max(0, (last - first).days + 1)


def balance(annual, unit, year, start=None, end=None, taken=0.0, pending=0.0, as_of=None):
    if unit not in LEGAL_FLOOR:
        raise ValueError("unit must be 'calendar' or 'working'")
    if annual <= 0 or taken < 0 or pending < 0:
        raise ValueError("annual must be positive; taken and pending cannot be negative")
    if start and end and end < start:
        raise ValueError("end date is before the start date")
    if (start and start.year > year) or (end and end.year < year):
        raise ValueError(f"not employed in {year} with these start and end dates")
    total = days_in_year(year)
    entitled = round(annual * employed_days(year, start, end) / total, 2)
    accrued = None
    if as_of is not None:
        accrued = round(annual * employed_days(year, start, min(as_of, end) if end else as_of) / total, 2)
    remaining = round(entitled - taken - pending, 2)
    warnings = []
    if annual < LEGAL_FLOOR[unit]:
        warnings.append(f"{annual:g} {unit} days a year is below the legal floor of about "
                        f"{LEGAL_FLOOR[unit]} {unit} days. Check the contract and the collective agreement.")
    if remaining < 0:
        warnings.append("More days used or requested than the entitlement for the year.")
    return {"year": year, "unit": unit, "annual_days": annual, "entitled_this_year": entitled,
            "accrued_to_date": accrued, "taken": taken, "pending": pending, "remaining": remaining,
            "warnings": warnings}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--annual", type=float, required=True, help="days a year in the company policy")
    p.add_argument("--unit", choices=sorted(LEGAL_FLOOR), required=True)
    p.add_argument("--year", type=int, required=True)
    p.add_argument("--start", type=dt.date.fromisoformat, help="start date, if it falls in --year")
    p.add_argument("--end", type=dt.date.fromisoformat, help="end date, if the contract ends in --year")
    p.add_argument("--taken", type=float, default=0.0, help="approved days already enjoyed")
    p.add_argument("--pending", type=float, default=0.0, help="requested days not yet enjoyed")
    p.add_argument("--as-of", type=dt.date.fromisoformat, help="also show what has accrued by this date")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)

    try:
        r = balance(a.annual, a.unit, a.year, a.start, a.end, a.taken, a.pending, a.as_of)
    except ValueError as e:
        p.error(str(e))
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"Entitled in {r['year']}: {r['entitled_this_year']:g} {r['unit']} days")
        if r["accrued_to_date"] is not None:
            print(f"Accrued by {a.as_of}: {r['accrued_to_date']:g}")
        print(f"Taken {r['taken']:g}, pending {r['pending']:g}, remaining {r['remaining']:g}")
        for w in r["warnings"]:
            print("WARNING", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
