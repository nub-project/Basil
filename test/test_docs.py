"""Run the code of the site pages and compare it with the output shown there.

A `basil run` block is a program and `bash run` is a basil command; the `text` block
that follows either is its output; a silent run needs none. `run error` expects a
failure. A block with title="name" is saved under that name for the rest of the page.
`<!-- stdin ... -->` is the input of the next run.
"""

import os
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.basil.words import FUNCTIONS, KEYWORDS, PI, TEST

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "website" / "src" / "content" / "docs"
LOCALES = DOCS, DOCS / "en"
PAGES = {
    "getting-started": "index installation first-program tutorial command-line",
    "language": "index values-and-types operators strings control-flow functions "
    "lists modules",
    "tools": "running testing format errors editors",
    "reference": "keywords built-ins grammar differences limitations compatibility",
}
# Words and commands of 2.0, which only the page about moving from it may name.
OLD_WORDS = (
    "ІНАКШЕ_ЯКЩО ЗУПИНИТИ ПРОДОВЖИТИ ПОВЕРНУТИ ТАКОЖ БРЕХНЯ НІЩО ДРУК ВВІД ВВІД_ЧИСЛА "
    "ОТРИМАТИ ЗАПУСК ДРУК_РЕЗУЛЬТАТУ ЧИ_МАСИВ ДОДАТИ ВИЛУЧИТИ РОЗШИРИТИ ІНІЦІАЛІЗАЦІЯ "
    "ДЕІНІЦІАЛІЗАЦІЯ ЦТ ВТ ЗТ СФ СТ colorama pyinstaller"
).split()

_PART = re.compile(
    r"^<!-- stdin\n(?P<stdin>.*?)^-->$|^```(?P<info>[^\n]*)\n(?P<body>.*?)^```$",
    re.MULTILINE | re.DOTALL,
)

# A terminal shows what the user types; a pipe does not, so echo it.
_LAUNCHER = """\
import builtins, sys

def input(prompt=""):
    print(prompt, end="", flush=True)
    line = sys.stdin.readline()
    if not line:
        raise EOFError
    line = line.rstrip("\\n")
    print(line)
    return line

builtins.input = input
from basil.cli import main
sys.exit(main(sys.argv[1:]))
"""


def _pages():
    for locale in LOCALES:
        yield locale / "index.mdx"
        for folder, names in PAGES.items():
            for name in names.split():
                yield locale / folder / f"{name}.md"


class Pages(unittest.TestCase):
    def test_every_page_exists_in_both_languages_and_no_other(self):
        found = [path for path in DOCS.rglob("*.md*")]
        self.assertCountEqual(found, list(_pages()))

    def test_the_reference_names_every_word(self):
        for locale in LOCALES:
            keywords = (locale / "reference/keywords.md").read_text(encoding="utf-8")
            built_ins = (locale / "reference/built-ins.md").read_text(encoding="utf-8")
            for word in KEYWORDS | {TEST}:
                self.assertIn(f"`{word}`", keywords, locale)
            for name in [*FUNCTIONS, PI]:
                self.assertRegex(built_ins, rf"`{name}\b", str(locale))

    def test_old_words_appear_only_where_the_move_is_described(self):
        old = re.compile(rf"(?<!\w)({'|'.join(OLD_WORDS)})(?!\w)")
        others = [
            ROOT / "README.md",
            ROOT / "CONTRIBUTING.md",
            ROOT / "website" / "astro.config.mjs",
            ROOT / "website" / "basil.tmLanguage.json",
        ]
        for path in [*_pages(), *others]:
            if path.stem == "differences":
                continue
            with self.subTest(path=path.relative_to(ROOT).as_posix()):
                self.assertEqual(old.findall(path.read_text(encoding="utf-8")), [])

    def test_examples_print_what_the_pages_show(self):
        for page in _pages():
            with self.subTest(page=page.relative_to(DOCS).as_posix()):
                self._check(page.read_text(encoding="utf-8"))

    def _check(self, text):
        stdin, pending = "", None
        with tempfile.TemporaryDirectory() as folder:
            folder = os.path.realpath(folder)
            for part in _PART.finditer(text):
                if part["stdin"] is not None:
                    stdin = part["stdin"]
                    continue
                language, *meta = part["info"].split() or [""]
                title = re.search(r'title="(.+?)"', part["info"])
                if pending == "" and language != "text":
                    pending = None
                if pending is not None:
                    # The command to type may stand between a program and its output.
                    if language == "bash" and "run" not in meta:
                        continue
                    self.assertEqual(language, "text", "a run block needs a text block")
                    self.assertEqual(pending, part["body"])
                    pending = None
                    continue
                name = title[1] if title else "програма.basil"
                if title or language == "basil":
                    path = Path(folder, name)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(part["body"], encoding="utf-8", newline="\n")
                if "run" in meta:
                    command = language == "bash"
                    args = shlex.split(part["body"])[1:] if command else [name]
                    pending = self._run(args, folder, stdin, failing="error" in meta)
                    stdin = ""
        self.assertIn(pending, (None, ""), "a run block needs a text block after it")

    def _run(self, args, folder, stdin, failing):
        result = subprocess.run(
            [sys.executable, "-c", _LAUNCHER, *args],
            cwd=folder,
            # Unbuffered, so that errors and output keep their order.
            env=os.environ
            | {"PYTHONPATH": str(ROOT / "src"), "PYTHONUNBUFFERED": "1"},
            input=stdin,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode != 0, failing, result.stdout)
        return result.stdout.replace(folder + os.sep, "/проєкт/")


if __name__ == "__main__":
    unittest.main()
