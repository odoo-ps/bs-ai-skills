"""Unit tests of the SKO brief renderer (the end-to-end cases are in tests/sko/README.md).
Run: python3 -m unittest discover -s tests/sko"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "sko" / "scripts"))

import build_brief  # noqa: E402


def brief(**pack):
    p = {"hours": 50, "fit": "orange", "why": ["Seven apps for a 50 h pack"], "note": "Raise a top-up."}
    p.update(pack)
    return {"client": "Demo", "platform": "Online", "version": "20.0", "run": 1, "language": "en", "pack": p,
            "salesperson": ["Was the website sold?"],
            "apps": [{"title": "Website", "flag": "orange", "points": ["Payment provider unknown", "Check: which one?"]}]}


class TestFit(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(build_brief.check(brief())[0], [])

    def test_colour_required(self):
        self.assertIn("pack.fit", " ".join(build_brief.check(brief(fit="blue"))[0]))

    def test_reasons_required_when_not_green(self):
        self.assertIn("pack.why", " ".join(build_brief.check(brief(why=[]))[0]))
        self.assertEqual(build_brief.check(brief(fit="green", why=[]))[0], [])

    def test_no_hour_estimate(self):
        self.assertIn("hour estimate", " ".join(build_brief.check(brief(note="About 75 h needed."))[0]))
        self.assertIn("hour estimate", " ".join(build_brief.check(brief(why=["needs 20 h more"]))[0]))
        data = brief()
        data["apps"][0]["points"] = ["Studio: ~5 h of fields"]
        self.assertIn("hour estimate", " ".join(build_brief.check(data)[0]))

    def test_plain_hour_fact_in_a_point_is_allowed(self):
        data = brief()
        data["apps"][0]["points"] = ["Orders shipped within 48 h", "Check: carrier?"]
        self.assertEqual(build_brief.check(data)[0], [])

    def test_old_brief_still_renders_with_its_colour(self):
        old = brief()
        old["pack"] = {"hours": 50, "estimate": 75, "spread": 25, "note": "Top-up."}
        self.assertEqual(build_brief.verdict(old["pack"]), "red")
        self.assertEqual(build_brief.check(old)[0], [])
        self.assertNotIn("75", build_brief.render(old, "demo"))

    def test_render_shows_colour_and_reasons_not_hours(self):
        page = build_brief.render(brief(fit="red", why=["Keg deposit does not exist"]), "demo")
        self.assertIn('class="pack red"', page)
        self.assertIn("Pack: too short", page)
        self.assertNotIn("50 h", page.split("<ul>")[0])          # no hour figure in the pack title
        self.assertIn("Keg deposit does not exist", page)
        self.assertNotIn("±", page)


class TestNeeds(unittest.TestCase):
    def errors(self, verdict, fit, ref="proof"):
        data = brief(fit=fit)
        data["needs"] = [{"need": "Keg deposit", "verdict": verdict, "ref": ref}]
        return " ".join(build_brief.check(data)[0])

    def test_confirmed_development_makes_the_pack_red(self):
        self.assertIn("must be red", self.errors("dev", "orange"))
        self.assertEqual(self.errors("dev", "red"), "")

    def test_possible_development_leaves_the_colour(self):
        self.assertEqual(self.errors("maybe_dev", "green"), "")

    def test_verdict_known_and_proved(self):
        self.assertIn("verdict", self.errors("custom", "red"))
        self.assertIn("no proof", self.errors("studio", "green", ref=""))

    def test_missing_needs_is_only_a_warning(self):
        errors, warnings = build_brief.check(brief())
        self.assertEqual(errors, [])
        self.assertIn("needs", " ".join(warnings))


if __name__ == "__main__":
    unittest.main()
