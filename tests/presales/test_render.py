"""Unit tests of the presales page renderer. Run: python3 -m unittest discover -s tests/presales"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "presales" / "scripts"))

import render  # noqa: E402

# 1x1 JPEG
JPEG = bytes.fromhex(
    "ffd8ffe000104a46494600010100000100010000ffdb004300080606070605080707070909080a0c140d0c0b0b0c1912130f141d1a1f1e1d1a1c1c"
    "20242e2720222c231c1c2837292c30313434341f27393d38323c2e333432ffc0000b080001000101011100ffc4001f000001050101010101010000"
    "0000000000000102030405060708090a0bffda0008010100003f00d2cf20ffd9")


def answer(**over):
    data = {"kind": "feature", "title": "Hide lines", "client": "Acme", "version": "saas-19.4", "date": "23/12/2026",
            "verdict": {"level": "standard", "text": "Standard since **19.0**."},
            "sections": [{"title": "Versions", "blocks": [{"table": {"head": ["v", "ok"], "rows": [
                ["18.0", {"text": "No", "tone": "no"}], ["19.0", {"text": "Yes", "tone": "yes"}]]}}]}],
            "answer": [{"p": "**HOW:** standard"}, {"steps": ["one", "two"]}, {"img": "s1.jpg"}]}
    data.update(over)
    return data


class RenderTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "s1.jpg").write_bytes(JPEG)

    def write(self, data):
        p = self.dir / "answer.json"
        p.write_text(json.dumps(data))
        return p

    def test_page_has_answer_copy_and_embedded_image(self):
        html_path, = render.render(self.write(answer()), pdf=False)
        page = html_path.read_text()
        self.assertEqual(html_path.name, "PRESALES_acme.html")
        self.assertIn('<b>HOW:</b> standard', page)
        self.assertIn('<p>1. one</p><p>2. two</p>', page)          # steps as paragraphs: they survive a paste
        self.assertIn('class="img-fluid" src="data:image/jpeg;base64,', page)
        self.assertIn('class="copy"', page)
        self.assertIn('<td class="no">No</td>', page)

    def test_text_is_escaped(self):
        page = render.page(answer(title="<script>x</script>"), self.dir)
        self.assertNotIn("<script>x</script>", page)
        self.assertIn("&lt;script&gt;", page)

    def test_french_labels(self):
        page = render.page(answer(lang="fr"), self.dir)
        self.assertIn("Copier la réponse", page)
        self.assertIn("Ticket presales", page)

    def test_errors(self):
        for bad, msg in [(answer(version=""), "missing key: version"),
                         (answer(kind="rfp"), "kind must be"),
                         (answer(verdict={"level": "maybe"}), "verdict.level"),
                         (answer(answer=[{"video": "x"}]), "unknown block"),
                         (answer(answer=[{"img": "nope.jpg"}]), "image not found")]:
            with self.assertRaisesRegex(render.RenderError, msg):
                render.page(bad, self.dir)

    def test_flow(self):
        page = render.page(answer(sections=[{"title": "Flow", "blocks": [{"flow": [
            {"box": "Shop"}, {"arrow": "webhook"}, {"box": "Odoo"}]}]}]), self.dir)
        self.assertIn('<td class="box">Shop</td><td class="arrow">webhook<br><span class="arr">&#10230;</span></td><td class="box">Odoo</td>', page)
        with self.assertRaisesRegex(render.RenderError, "box or arrow"):
            render.page(answer(answer=[{"flow": [{"x": 1}]}]), self.dir)

    def test_pdf(self):
        written = render.render(self.write(answer()))
        self.assertTrue(written[1].read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
