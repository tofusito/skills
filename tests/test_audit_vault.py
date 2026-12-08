import datetime as dt
import importlib.util
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "audit_vault", ROOT / "skills/vault-link-audit/scripts/audit_vault.py")
av = importlib.util.module_from_spec(spec)
spec.loader.exec_module(av)

TODAY = dt.date(2026, 12, 8)


class VaultAudit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text="x"):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def broken_targets(self, **kw):
        return [b["target"] for b in av.audit(self.root, TODAY, **kw)["broken_links"]]

    def test_valid_link_forms_resolve(self):
        self.write("Projects/Sub/Plan.md", "plan")
        self.write("Areas/Café.md", "accent")
        self.write("img/photo.png", "png")
        self.write("Home.md", "\n".join([
            "[[Plan]] [[plan|alias]] [[Plan#Heading]] [[Plan#^block]]",
            "[[Projects/Sub/Plan]] [[Sub/Plan]] [[Café]] [[Caf%C3%A9]] ![[photo.png]]",
            "| a | [[Plan\\|alias in table]] |",
            "[[./Projects/Sub/Plan]]",
        ]))
        self.assertEqual(self.broken_targets(), [])

    def test_broken_links_are_reported_with_line(self):
        self.write("Home.md", "ok\n[[Missing note]]\n[[Folder/Nope|x]]")
        report = av.audit(self.root, TODAY)
        self.assertEqual([(b["line"], b["target"]) for b in report["broken_links"]],
                         [(2, "Missing note"), (3, "Folder/Nope")])

    def test_links_in_code_are_ignored(self):
        self.write("Guide.md", "```\n[[Example]]\n```\nuse `[[Example]]` like this")
        self.assertEqual(self.broken_targets(), [])

    def test_nested_fences(self):
        self.write("Guide.md", "````\n```\n[[InsideFence]]\n```\n````\n[[AfterFence]]")
        self.assertEqual(self.broken_targets(), ["AfterFence"])

    def test_empty_files_are_not_duplicates(self):
        self.write("a.md", "")
        self.write("b.md", "")
        self.assertEqual(av.audit(self.root, TODAY)["duplicates"], [])

    def test_trash_and_obsidian_are_skipped(self):
        self.write(".trash/Old.md", "[[Gone]]")
        self.write(".obsidian/x.md", "[[Gone]]")
        self.write("A.md", "[[Old]]")
        self.assertEqual(self.broken_targets(), ["Old"])

    def test_exact_duplicates_grouped(self):
        self.write("a.md", "same")
        self.write("b/c.md", "same")
        self.write("d.md", "different")
        self.assertEqual(av.audit(self.root, TODAY)["duplicates"], [["a.md", "b/c.md"]])

    def test_overdue_dates(self):
        self.write("Late.md", "---\nnext_review: 2026-11-01\n---\nbody")
        self.write("Done.md", "---\ndue: 2026-11-01\nupdated: 2026-11-20\n---\nbody")
        self.write("Future.md", "---\ndue: 2027-01-01\n---\nbody")
        overdue = {o["file"]: o["probably_done"] for o in av.audit(self.root, TODAY)["overdue"]}
        self.assertEqual(overdue, {"Late.md": False, "Done.md": True})

    def test_only_limits_scope(self):
        self.write("A.md", "[[Nope A]]")
        self.write("B.md", "[[Nope B]]")
        self.assertEqual(self.broken_targets(only=["B.md"]), ["Nope B"])

    def test_exit_code(self):
        self.write("A.md", "[[Nope]]")
        self.assertEqual(av.main([str(self.root), "--today", "2026-12-08"]), 1)
        (self.root / "Nope.md").write_text("now here")
        self.assertEqual(av.main([str(self.root), "--today", "2026-12-08"]), 0)
        self.assertEqual(av.main(["--only", "A.md", str(self.root), "--today", "2026-12-08"]), 0)


if __name__ == "__main__":
    unittest.main()
