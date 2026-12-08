import datetime as dt
import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "vacation_balance", ROOT / "skills/spanish-vacation-balance/scripts/vacation_balance.py")
vb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vb)


class Balance(unittest.TestCase):
    def test_full_year(self):
        r = vb.balance(30, "calendar", 2026, taken=10, pending=5)
        self.assertEqual((r["entitled_this_year"], r["remaining"], r["warnings"]), (30, 15, []))

    def test_prorated_from_start_date(self):
        # 2026-07-01 to 2026-12-31 is 184 of 365 days.
        r = vb.balance(23, "working", 2026, start=dt.date(2026, 7, 1))
        self.assertEqual(r["entitled_this_year"], round(23 * 184 / 365, 2))

    def test_leap_year(self):
        r = vb.balance(30, "calendar", 2028, start=dt.date(2028, 12, 31))
        self.assertEqual(r["entitled_this_year"], round(30 / 366, 2))

    def test_start_before_year_counts_whole_year(self):
        r = vb.balance(22, "working", 2026, start=dt.date(2020, 5, 4))
        self.assertEqual(r["entitled_this_year"], 22)

    def test_contract_end(self):
        r = vb.balance(30, "calendar", 2026, end=dt.date(2026, 6, 30))
        self.assertEqual(r["entitled_this_year"], round(30 * 181 / 365, 2))

    def test_accrued_to_date(self):
        r = vb.balance(30, "calendar", 2026, as_of=dt.date(2026, 1, 31))
        self.assertEqual(r["accrued_to_date"], round(30 * 31 / 365, 2))

    def test_below_legal_floor_warns(self):
        self.assertTrue(vb.balance(20, "working", 2026)["warnings"])
        self.assertTrue(vb.balance(25, "calendar", 2026)["warnings"])

    def test_overdrawn_warns(self):
        r = vb.balance(22, "working", 2026, taken=20, pending=5)
        self.assertEqual(r["remaining"], -3)
        self.assertIn("More days", r["warnings"][-1])

    def test_bad_input(self):
        for kw in [dict(unit="hours"), dict(annual=0), dict(taken=-3),
                   dict(start=dt.date(2026, 6, 1), end=dt.date(2026, 5, 1)),
                   dict(start=dt.date(2027, 1, 1)), dict(end=dt.date(2025, 12, 31))]:
            args = dict(annual=22, unit="working", year=2026) | kw
            with self.assertRaises(ValueError, msg=kw):
                vb.balance(**args)


if __name__ == "__main__":
    unittest.main()
