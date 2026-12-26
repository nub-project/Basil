import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.basil.formatter import Options, format_source
from src.basil.interpreter import parse
from src.basil.lexer import Token

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "test" / "run"

# Constructs that the programs in test/run/ lack.
TRICKY = [
    "ЯКЩО х ТОДІ\n1\nІНАКШЕ ЯКЩО у ТОДІ\n2\nКІНЕЦЬ\n3",
    "ЯКЩО х ТОДІ;1;А_ЯКЩО у ТОДІ 2\n# перед інакше\nІНАКШЕ;3;КІНЕЦЬ",
    "ЯКЩО х ТОДІ 1 А_ЯКЩО у ТОДІ\n2\nКІНЕЦЬ",
    "ДЛЯ і=-1 ДО 10 КРОК -(-2) ТОДІ ДАЛІ\nДЛЯ х СЕРЕД [1,[2]] ТОДІ\nПЕРЕРВИ\nКІНЕЦЬ",
    "ф(ФУНКЦІЯ(а,б)\nПОВЕРНИ -а^-б\nКІНЕЦЬ,ФУНКЦІЯ()->-1)",
    "ФУНКЦІЯ ()\nКІНЕЦЬ ()\nЗМІННА х=[ФУНКЦІЯ()\nКІНЕЦЬ [0],- - 1]",
    '"\\n\\t\\"\\\\"+";"+"КІНЕЦЬ"\n-007+1.50 # кінець без нового рядка',
    'ПЕРЕКОНАЙСЯ НЕ -х==1 ТА ПРАВДА,"ні"\nПОКИ х ТОДІ х=х-1',
]


def tree(node):
    if isinstance(node, Token):
        return node.type, node.value
    if isinstance(node, (list, tuple)):
        return [tree(item) for item in node]
    if hasattr(node, "pos_start"):
        fields = vars(node).items()
        return type(node).__name__, {
            name: tree(value)
            for name, value in fields
            if name not in ("pos_start", "pos_end")
        }
    return node


class FormatterTest(unittest.TestCase):
    def format(self, source, options=Options()):
        result, error = format_source("тест", source, options)
        self.assertIsNone(error, error and error.as_string())
        return result

    def assert_formats(self, source, expected, options=Options()):
        self.assertEqual(self.format(source, options), expected)
        self.assertEqual(self.format(expected, options), expected)


class LayoutTest(FormatterTest):
    def test_spaces(self):
        self.assert_formats(
            "ЗМІННА   х=-1+ -  2*( 3 ^-х )\n"
            "ДРУКУЙ (х [ 0 ] ,[ 1 ,2 ] , ф ( ) ( ),- х)   ;х= х- 1\n"
            "ФУНКЦІЯ ф (а ,б)->а- - б\n"
            "ФУНКЦІЯ () -> НЕ(ПРАВДА)\n",
            "ЗМІННА х = -1 + -2 * (3 ^ -х)\n"
            "ДРУКУЙ(х[0], [1, 2], ф()(), -х); х = х - 1\n"
            "ФУНКЦІЯ ф(а, б) -> а - -б\n"
            "ФУНКЦІЯ() -> НЕ (ПРАВДА)\n",
        )

    def test_indentation(self):
        self.assert_formats(
            "ФУНКЦІЯ ф()\n  ПОКИ 1 ТОДІ\nЯКЩО 2 ТОДІ\n3\n\tА_ЯКЩО 4 ТОДІ 5\n"
            "      ІНАКШЕ\n6\nКІНЕЦЬ\n КІНЕЦЬ\n  КІНЕЦЬ",
            "ФУНКЦІЯ ф()\n    ПОКИ 1 ТОДІ\n        ЯКЩО 2 ТОДІ\n            3\n"
            "        А_ЯКЩО 4 ТОДІ 5\n        ІНАКШЕ\n            6\n"
            "        КІНЕЦЬ\n    КІНЕЦЬ\nКІНЕЦЬ\n",
        )

    def test_blank_lines(self):
        self.assert_formats("\n\n1\n\n\n\n\n2  \n \n\n", "1\n\n\n2\n")

    def test_empty_program(self):
        self.assert_formats("", "")
        self.assert_formats("  \n\n", "")

    def test_comments(self):
        self.assert_formats(
            "  # початок  \nЯКЩО 1 ТОДІ# чому\n# перший\n2 #  другий\n"
            "    # ще в блоці\nІНАКШЕ\n    3\n# уже зовні\nКІНЕЦЬ\n      # кінець",
            "# початок\nЯКЩО 1 ТОДІ  # чому\n    # перший\n    2  #  другий\n"
            "    # ще в блоці\nІНАКШЕ\n    3\n# уже зовні\nКІНЕЦЬ\n# кінець\n",
        )

    def test_options(self):
        options = Options("\t", "\r\n", False, False)
        result = self.format("ПОКИ 1 ТОДІ\n2 # три  \nКІНЕЦЬ\n", options)
        self.assertEqual(result, "ПОКИ 1 ТОДІ\r\n\t2  # три  \r\nКІНЕЦЬ")

    def test_syntax_error(self):
        for source in ("ДРУКУЙ(", "ЯКЩО 1 ТОДІ\n", '"', "@"):
            with self.subTest(source):
                result, error = format_source("тест", source, Options())
                self.assertIsNone(result)
                self.assertIsNotNone(error)


class PreservationTest(FormatterTest):
    def test_programs(self):
        programs = {path.name: path for path in RUN.glob("*.basil")}
        self.assertTrue(programs)
        sources = {
            name: path.read_text(encoding="utf-8-sig")
            for name, path in programs.items()
        }
        sources |= {source: source for source in TRICKY}
        for name, source in sources.items():
            with self.subTest(name):
                result = self.format(source)
                self.assertEqual(
                    tree(parse(name, result)[0]), tree(parse(name, source)[0])
                )
                self.assertEqual(self.format(result), result)


class CommandTest(unittest.TestCase):
    MESSY, CLEAN = "ЗМІННА х=1\n".encode(), "ЗМІННА х = 1\n".encode()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.write(".editorconfig", b"root = true\n")

    def write(self, name, data):
        path = self.folder / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
        return path

    def basil(self, *args, stdin=b""):
        return subprocess.run(
            [sys.executable, ROOT / "tools" / "basil.py", "format", *args],
            input=stdin,
            capture_output=True,
            cwd=self.folder,
            timeout=30,
        )

    def assert_result(self, result, code, stdout=b""):
        self.assertEqual(
            (result.returncode, result.stdout),
            (code, stdout),
            result.stderr.decode(),
        )

    def test_rewrites_basil_files_of_folders(self):
        first = self.write("а.basil", self.MESSY)
        second = self.write("вкладена/б.test.basil", self.MESSY)
        other = self.write("в.txt", self.MESSY)
        self.assert_result(self.basil(), 0)
        self.assertEqual(first.read_bytes(), self.CLEAN)
        self.assertEqual(second.read_bytes(), self.CLEAN)
        self.assertEqual(other.read_bytes(), self.MESSY)

    def test_check(self):
        messy = self.write("а.basil", self.MESSY)
        self.write("б.basil", self.CLEAN)
        result = self.basil("--check", "а.basil", "б.basil")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.decode().split(), ["а.basil"])
        self.assertEqual(messy.read_bytes(), self.MESSY)
        self.assert_result(self.basil("--check", "б.basil"), 0)

    def test_stdout(self):
        path = self.write("а.basil", self.MESSY)
        self.assert_result(self.basil("--stdout", "а.basil"), 0, self.CLEAN)
        self.assertEqual(path.read_bytes(), self.MESSY)

    def test_standard_input(self):
        self.assert_result(self.basil("-", stdin=self.MESSY), 0, self.CLEAN)
        self.assert_result(self.basil("--check", "-", stdin=self.CLEAN), 0)
        self.write(
            ".editorconfig",
            b"root = true\n[*.basil]\nend_of_line = crlf\nindent_style = tab\n",
        )
        result = self.basil("-", stdin="ПОКИ 0 ТОДІ\n1\nКІНЕЦЬ".encode())
        expected = "ПОКИ 0 ТОДІ\r\n\t1\r\nКІНЕЦЬ\r\n".encode()
        self.assert_result(result, 0, expected)

    def test_line_endings_and_bom(self):
        path = self.write("а.basil", b"\xef\xbb\xbf1\r\n2\r")
        self.assertEqual(self.basil("--check", "а.basil").returncode, 1)
        self.assert_result(self.basil("а.basil"), 0)
        self.assertEqual(path.read_bytes(), b"\xef\xbb\xbf1\n2\n")

    def test_broken_files_are_left_alone(self):
        broken = self.write("а.basil", "х=(\n".encode())
        binary = self.write("б.basil", b'"\xff"\n')
        good = self.write("в.basil", self.MESSY)
        result = self.basil()
        self.assert_result(result, 1)
        errors = result.stderr.decode()
        self.assertIn("Невірний синтаксис", errors)
        self.assertIn("UTF-8", errors)
        self.assertNotIn("Traceback", errors)
        self.assertEqual(broken.read_bytes(), "х=(\n".encode())
        self.assertEqual(binary.read_bytes(), b'"\xff"\n')
        self.assertEqual(good.read_bytes(), self.CLEAN)

    def test_wrong_calls(self):
        self.write("а.basil", self.CLEAN)
        for args in [
            ["--нема"],
            ["нема.basil"],
            ["--check", "--stdout", "а.basil"],
            ["-", "а.basil"],
            ["--stdout"],
        ]:
            with self.subTest(args=args):
                self.assert_result(self.basil(*args), 2)


if __name__ == "__main__":
    unittest.main()
