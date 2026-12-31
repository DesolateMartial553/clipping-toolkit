"""Checks that the docs still match the tools. Run: uv run python -m unittest discover tests"""
import re
import subprocess
import sys
import tomllib
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".claude/skills/clipper/SKILL.md"
DOCS = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md")), SKILL]
TEXT = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in DOCS}
FLAG = re.compile(r"(?<![\w-])--[a-z][a-z-]*")


def helps():
    """{tool name: the flags its --help lists}"""
    names = [p.stem for p in (ROOT / "tools").glob("*.py") if p.stem != "common"]

    def flags(name):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / f"{name}.py"), "--help"], capture_output=True)
        assert r.returncode == 0, r.stderr.decode()
        return set(FLAG.findall(r.stdout.decode("utf-8").split("\noptions:", 1)[1]))
    with ThreadPoolExecutor(2) as pool:
        return dict(zip(names, pool.map(flags, names)))


def anchors(text):
    """The names GitHub gives to the headings of a page."""
    text = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
    return {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in re.findall(r"^#+ (.+)$", text, re.M)}


class Docs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.flags = helps()

    def test_links_lead_somewhere(self):
        for name, text in TEXT.items():
            for link in re.findall(r"\]\(([^)\s]+)\)", text):
                if re.match(r"[a-z]+:", link):
                    self.assertTrue(link.startswith("https://"), f"{name}: {link}")
                    continue
                path, _, anchor = link.partition("#")
                target = (ROOT / name).parent / path if path else ROOT / name
                self.assertTrue(target.exists(), f"{name}: {link}")
                if anchor:
                    self.assertIn(anchor, anchors(target.read_text(encoding="utf-8")), f"{name}: {link}")

    def test_commands_use_options_that_exist(self):
        seen = 0
        for name, text in TEXT.items():
            for tool, rest in re.findall(r"tools/(\w+)\.py([^`\n]*)", text):
                self.assertIn(tool, self.flags, name)
                for flag in FLAG.findall(rest):
                    seen += 1
                    self.assertIn(flag, self.flags[tool], f"{name}: tools/{tool}.py{rest}")
        self.assertGreater(seen, 30)

    def test_options_named_on_their_own_exist(self):
        known = set().union(*self.flags.values())
        for name, text in TEXT.items():
            for flag in re.findall(r"`(--[a-z][a-z-]*)", text):
                self.assertIn(flag, known, name)

    def test_readme_explains_every_option(self):
        parts = re.split(r"^### (\w+)\.py: .*$", TEXT["README.md"].split("\n## /clipper")[0], flags=re.M)
        sections = dict(zip(parts[1::2], parts[2::2]))
        self.assertEqual(set(sections), set(self.flags))
        for tool, text in sections.items():
            self.assertEqual(set(FLAG.findall(text)), self.flags[tool] - {"--help"}, tool)

    def test_skill_is_one_the_assistants_accept(self):
        text = SKILL.read_text(encoding="utf-8")
        head = dict(re.findall(r"^(\w+): (.+)$", text.split("---")[1], re.M))
        self.assertEqual(head["name"], SKILL.parent.name)
        self.assertLessEqual(len(head["description"]), 1024)
        # Claude Code replaces $0, $1 and so on with the words typed after /clipper
        self.assertEqual(re.findall(r"\$(?:\d|ARGUMENTS).*", text), [])

    def test_pip_and_uv_install_the_same(self):
        listed = [x for x in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines() if x and x[0] != "#"]
        self.assertEqual(listed, tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["dependencies"])


if __name__ == "__main__":
    unittest.main()
