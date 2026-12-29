"""Unit tests of the kick-off renderers' checks. Run: python3 -m unittest discover -s tests/kickoff"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "kickoff" / "scripts"))

import analysis  # noqa: E402
import guide  # noqa: E402
import phasing  # noqa: E402
from common import Report  # noqa: E402

GUIDE = {"client": "Test client", "language": "en", "sections": [
    {"title": "The company", "goal": "understand them", "questions": ["Tell us about the company?", "Who decides?"]},
    {"title": "Selling", "goal": "follow a sale", "questions": ["Walk me through a sale.", "Alias domain: Odoo or private?"]},
]}


def checked(fn, *args):
    report = Report()
    fn(*args, report)
    return report


def ko1(**extra):
    data = {"language": "en", "answers": {k: "answered" for k in guide.question_keys(GUIDE)},
            "documents": ["Customer list"]}
    data.update(extra)
    return data


def plan(**extra):
    data = {"client": "Test client", "language": "en", "golive": "1 June", "months": ["Jan", "Feb", "Mar", "Apr"],
            "golive_at": 3, "pack": 40, "pm": {"hours": 6},
            "phases": [{"apps": "Sales · Invoicing", "does": "Quotes and invoices", "hours": 20, "start": 0, "end": 2},
                       {"apps": "Inventory", "does": "Stock and deliveries", "hours": 14, "start": 2, "end": 3}]}
    data.update(extra)
    return data


class TestGuide(unittest.TestCase):
    def test_valid_guide(self):
        self.assertEqual(checked(guide.check, GUIDE).errors, [])

    def test_question_keys(self):
        self.assertEqual(guide.question_keys(GUIDE), ["1.1", "1.2", "2.1", "2.2"])

    def test_duplicate_and_jargon_are_refused(self):
        bad = {**GUIDE, "sections": GUIDE["sections"] + [
            {"title": "Making", "goal": "brew", "questions": ["Who decides?", "Which bill of materials per beer?"]}]}
        errors = " ".join(checked(guide.check, bad).errors)
        self.assertIn("asked twice", errors)
        self.assertIn("bill of materials", errors)


    def test_domain_question_is_added_when_forgotten_never_blocking(self):
        data = {**GUIDE, "sections": [{**GUIDE["sections"][0], "questions": ["Who decides?"]}]}
        self.assertEqual(checked(guide.check, data).errors, [])
        self.assertTrue(guide.add_domain_question(data))
        self.assertEqual(data["sections"][0]["questions"][-1], "Alias domain: Odoo or private?")
        self.assertFalse(guide.add_domain_question(data))

    def test_domain_question_is_recalled_without_an_answer(self):
        key = guide.domain_key(GUIDE)
        self.assertEqual(analysis.domain_reminder(ko1(), GUIDE), [])
        forgotten = ko1(answers={**ko1()["answers"], key: "missing"})
        self.assertIn("Alias domain", analysis.render(forgotten, GUIDE))
        self.assertTrue(analysis.ready(forgotten))
        listed = {**forgotten, "missing": [{"q": key, "text": "Domain to confirm", "who": "SPoC"}]}
        self.assertEqual(analysis.domain_reminder(listed, GUIDE), [])

    def test_everyday_french_words_are_not_jargon(self):
        ok = {**GUIDE, "sections": GUIDE["sections"] + [
            {"title": "Livraison", "goal": "livrer",
             "questions": ["Livrez-vous par la route ?", "Tenez-vous un journal de caisse ?"]}]}
        self.assertEqual(checked(guide.check, ok).errors, [])

    def test_wrong_shapes_are_errors(self):
        self.assertIn("non-empty list", " ".join(checked(guide.check, {**GUIDE, "sections": "x"}).errors))
        self.assertIn("must be an object", " ".join(checked(guide.check, {**GUIDE, "sections": ["x"]}).errors))


class TestAnalysis(unittest.TestCase):
    def test_coverage_counts_answered_and_skipped(self):
        data = ko1()
        data["answers"]["2.2"] = "skipped"
        data["answers"]["1.2"] = "missing"
        self.assertEqual(analysis.coverage(data, GUIDE), (3, 4))

    def test_every_question_needs_a_status(self):
        data = ko1()
        del data["answers"]["2.1"]
        data["answers"]["9.9"] = "answered"
        errors = " ".join(checked(analysis.check, data, GUIDE).errors)
        self.assertIn("2.1 needs a status", errors)
        self.assertIn("9.9 is not in the guide", errors)

    def test_blocking_needs_a_topic_and_closes_readiness(self):
        data = ko1(blocking=[{"text": "Excise rule unknown", "who": "accountant"}])
        self.assertIn("short 'topic'", " ".join(checked(analysis.check, data, GUIDE).errors))
        self.assertFalse(analysis.ready(data))
        self.assertTrue(analysis.ready(ko1()))


    def test_wrong_shapes_are_errors(self):
        self.assertIn("answers must map", " ".join(checked(analysis.check, ko1(answers=[]), GUIDE).errors))
        self.assertIn("wrong shape", " ".join(checked(analysis.check, ko1(blocking=["text"]), GUIDE).errors))


class TestPhasing(unittest.TestCase):
    def test_valid_plan(self):
        self.assertEqual(checked(phasing.check, plan()).errors, [])

    def test_phases_are_named_by_the_renderer(self):
        bad = plan()
        bad["phases"][0]["name"] = "MVP 1"
        self.assertIn("named Phase 1", " ".join(checked(phasing.check, bad).errors))
        names = [p["name"] for p in phasing.payload(plan(), None)["phases"]]
        self.assertEqual(names, ["Phase 1", "Phase 2"])

    def test_project_management_is_required_and_about_15_percent(self):
        self.assertIn("pm.hours", " ".join(checked(phasing.check, plan(pm={})).errors))
        self.assertIn("usually about 15%", " ".join(checked(phasing.check, plan(pm={"hours": 1})).warnings))

    def test_internal_words_never_reach_the_client(self):
        bad = plan()
        bad["phases"][1]["does"] = "Stock, risk on lots"
        self.assertIn("internal", " ".join(checked(phasing.check, bad).errors))

    def test_phase_shape(self):
        self.assertIn("must be an object", " ".join(checked(phasing.check, plan(phases=["x"])).errors))
        self.assertIn("non-empty list", " ".join(checked(phasing.check, plan(phases=[])).errors))

    def test_months_are_bounded(self):
        bad = plan()
        bad["phases"][1]["end"] = 9
        self.assertIn("start < end", " ".join(checked(phasing.check, bad).errors))

    def test_provisional_follows_open_blocking_points(self):
        self.assertEqual(phasing.provisional(plan(), ko1()), "")
        blocked = ko1(blocking=[{"topic": "excise rule", "text": "…"}])
        self.assertIn("excise rule", phasing.provisional(plan(), blocked))
        self.assertIn("excise rule", phasing.payload(plan(), blocked)["provisional"])

    def test_sales_wording_is_not_internal(self):
        ok = plan()
        ok["phases"][0]["does"] = "Suivi commercial des opportunités"
        self.assertEqual(checked(phasing.check, ok).errors, [])

    def test_wrong_types_are_errors_not_crashes(self):
        bad = plan(golive_at="June", months=[])
        bad["phases"][0]["start"] = "Jan"
        errors = " ".join(checked(phasing.check, bad).errors)
        self.assertIn("months must list", errors)
        self.assertIn("golive_at", errors)
        self.assertIn("start < end", errors)

    def test_provisional_never_empty(self):
        blocked = ko1(blocking=[{"text": "**Excise rule** unknown until the accountant answers"}])
        self.assertIn("Excise rule unknown until", phasing.provisional(plan(), blocked))

    def test_render_embeds_data_safely(self):
        page = phasing.render(plan(client="A </script> B"), None)
        self.assertNotIn("A </script> B", page)


if __name__ == "__main__":
    unittest.main()
