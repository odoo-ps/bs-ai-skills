"""Every skill has a complete SKILL.md: a file emptied or broken by a merge must never be pushed.
Run: python3 -m unittest discover -s tests/repo"""

import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2] / "skills"


class TestSkillFiles(unittest.TestCase):
    def test_every_skill_md_is_complete(self):
        folders = sorted(p for p in SKILLS.iterdir() if p.is_dir())
        self.assertTrue(folders)
        for folder in folders:
            with self.subTest(skill=folder.name):
                text = (folder / "SKILL.md").read_text(encoding="utf-8")
                self.assertGreater(len(text.splitlines()), 30, "SKILL.md too short: emptied?")
                head = re.match(r"---\n(.*?)\n---\n", text, re.S)
                self.assertTrue(head, "no front matter")
                self.assertRegex(head.group(1), rf"(?m)^name: {re.escape(folder.name)}$")
                self.assertRegex(head.group(1), r"(?m)^description:")
                self.assertRegex(head.group(1), r'version: "\d+\.\d+"')
                self.assertNotIn("<<<<<<<", text)

    def test_no_empty_or_conflicted_file(self):
        for path in SKILLS.rglob("*"):
            if path.is_file() and path.suffix in (".md", ".py", ".js", ".css", ".html"):
                with self.subTest(file=str(path.relative_to(SKILLS))):
                    text = path.read_text(encoding="utf-8")
                    self.assertTrue(text.strip(), "empty file")
                    self.assertNotRegex(text, r"(?m)^(<<<<<<<|>>>>>>>) ")


if __name__ == "__main__":
    unittest.main()
