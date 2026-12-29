"""Unit tests of the test-database runner. Run: python3 -m unittest discover -s tests/demo"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "demo" / "scripts"))

import run  # noqa: E402


class TestRun(unittest.TestCase):
    def test_only_qs_databases_are_touched(self):
        with self.assertRaises(SystemExit):
            run.guard("client_prod")
        run.guard("qs_brewery_p1")

    def test_script_is_committed_only_when_it_ends_cleanly(self):
        program = run.compose("x = 1\n\nprint(x)", "def helper():\n    pass")
        self.assertTrue(program.startswith("def helper():"))
        self.assertIn("try:\n    x = 1\n\n    print(x)\n    env.cr.commit()", program)
        self.assertIn("env.cr.rollback()", program)
        compile(program, "<program>", "exec")

    def test_build_never_overwrites_an_existing_database(self):
        original = run.exists
        run.exists = lambda db: True
        try:
            with self.assertRaises(SystemExit) as stopped:
                run.build("qs_brewery", "saas-19.4", "stock")
            self.assertIn("--force", str(stopped.exception.code))
        finally:
            run.exists = original

    def test_seed_closes_documents_without_wizards(self):
        seed = (Path(run.HERE) / "seed.py").read_text(encoding="utf-8")
        for key in ("skip_consumption", "skip_expired", "skip_backorder", "_ensure_done", "env.flush_all()"):
            self.assertIn(key, seed)

    def test_phases_sort_by_number(self):
        names = ["qs_x_phase10.zip", "qs_x_phase2.zip", "qs_x_phase1.zip"]
        expected = ["qs_x_phase1.zip", "qs_x_phase2.zip", "qs_x_phase10.zip"]
        self.assertEqual(sorted(names, key=run.phase_number), expected)

    def test_restore_needs_the_project_note(self):
        with self.assertRaises(SystemExit) as stopped:
            run.restore("/nonexistent/client")
        self.assertIn("project.json", str(stopped.exception.code))

    def test_seed_helpers_compile(self):
        seed = (Path(run.HERE) / "seed.py").read_text(encoding="utf-8")
        compile(run.compose("pass", seed), "<seed>", "exec")

    def test_copy_button_is_added_once(self):
        once = run.with_copy_button("<html><body><p>x</p></body></html>")
        self.assertIn("application/vnd.odoo.odoo-editor", once)
        self.assertTrue(once.endswith("</body></html>"))
        self.assertEqual(run.with_copy_button(once), once)


if __name__ == "__main__":
    unittest.main()
