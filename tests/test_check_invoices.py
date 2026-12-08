import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "check_invoices", ROOT / "skills/spanish-invoice-check/scripts/check_invoices.py")
ci = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ci)


def row(**kw):
    base = {"file": "a.pdf", "issuer": "Ejemplo SL", "nif": "B12345674", "number": "F-1",
            "date": "2026-03-10", "base": "100,00", "vat_rate": "21", "vat_amount": "21,00", "total": "121,00"}
    base.update(kw)
    return base


class TaxIds(unittest.TestCase):
    def test_valid(self):
        for tid in ("12345678Z", "X1234567L", "Y0000000Z", "B12345674", "A58818501", "Q2826000H", "b-1234567-4"):
            self.assertTrue(ci.valid_tax_id(tid), tid)

    def test_invalid(self):
        for tid in ("12345678A", "X1234567A", "B12345675", "Q28260001", "", "HELLO"):
            self.assertFalse(ci.valid_tax_id(tid), tid)


class Numbers(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(ci.to_number("1.234,56"), 1234.56)
        self.assertEqual(ci.to_number("1,234.56"), 1234.56)
        self.assertEqual(ci.to_number("1234,5"), 1234.5)
        self.assertEqual(ci.to_number("99 €"), 99.0)
        self.assertIsNone(ci.to_number(""))


class Checks(unittest.TestCase):
    def run_one(self, **kw):
        return ci.check([row(**kw)], today="2026-12-01")[0]

    def test_ok(self):
        r = self.run_one()
        self.assertEqual(r["status"], "ok", r["notes"])
        self.assertEqual(r["quarter"], "2026-Q1")

    def test_wrong_vat(self):
        r = self.run_one(vat_amount="20,00", total="120,00")
        self.assertEqual(r["status"], "error")
        self.assertIn("VAT should be 21.00", r["notes"])

    def test_wrong_total(self):
        self.assertIn("total should be 121.00", self.run_one(total="125,00")["notes"])

    def test_withholding(self):
        r = self.run_one(withholding="15,00", total="106,00")
        self.assertEqual(r["status"], "ok", r["notes"])

    def test_bad_id(self):
        self.assertIn("check digit", self.run_one(nif="B12345675")["notes"])

    def test_warnings(self):
        r = self.run_one(date="2027-01-01", vat_rate="7", vat_amount="7", total="107")
        self.assertEqual(r["status"], "warning")
        self.assertIn("future", r["notes"])
        self.assertIn("unusual VAT rate 7%", r["notes"])

    def test_missing(self):
        r = self.run_one(number="")
        self.assertIn("missing number", r["notes"])

    def test_duplicate(self):
        res = ci.check([row(), row(file="b.pdf", nif="b-12345674", number="f-1")], today="2026-12-01")
        self.assertEqual(res[1]["status"], "error")
        self.assertIn("duplicate of a.pdf", res[1]["notes"])

    def test_report_and_exit_code(self):
        import json, tempfile, os
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "in.json")
            with open(src, "w") as fh:
                json.dump([row(), row(file="c.pdf", number="F-2", total="999")], fh)
            out = os.path.join(d, "out.csv")
            self.assertEqual(ci.main([src, "--csv", out]), 1)
            text = open(out, encoding="utf-8").read()
            self.assertIn("status", text.splitlines()[0])
            self.assertEqual(len(text.splitlines()), 3)


if __name__ == "__main__":
    unittest.main()
