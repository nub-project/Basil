import unittest
from pathlib import Path

from src.basil.formatter import Options, format_source
from src.basil.interpreter import parse
from src.basil.lexer import Token

RUN = Path(__file__).resolve().parent / "run"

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


if __name__ == "__main__":
    unittest.main()
