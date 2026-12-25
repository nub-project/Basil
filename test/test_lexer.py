import io
import unittest
from contextlib import redirect_stdout

from src.basil.interpreter import Interpreter, parse
from src.basil.lexer import Lexer

from .test_cli import basil


def tokens(source):
    result, error = Lexer("<тест>", source).make_tokens()
    if error:
        raise AssertionError(error.as_string())
    return [(token.type, token.value) for token in result[:-1]]


class CommentTest(unittest.TestCase):
    def test_on_the_last_line(self):
        self.assertEqual(tokens("# кінець"), [("COMMENT", "# кінець")])

    def test_after_code(self):
        self.assertEqual(
            tokens("1 # один\n2"),
            [
                ("INT", 1),
                ("COMMENT", "# один"),
                ("NEWLINE", "\n"),
                ("INT", 2),
            ],
        )

    def test_parser_skips_them(self):
        for source in (
            "# тільки коментар",
            "ЗМІННА х = 1 # після коду",
            "ЯКЩО 1 ТОДІ # умова\n    1 # тіло\nКІНЕЦЬ # кінець",
        ):
            with self.subTest(source):
                self.assertIsNone(parse("<тест>", source)[1])


class SeparatorTest(unittest.TestCase):
    def test_semicolon_differs_from_a_new_line(self):
        self.assertEqual(
            tokens("1;2\n"),
            [("INT", 1), ("NEWLINE", ";"), ("INT", 2), ("NEWLINE", "\n")],
        )

    def test_windows_line_endings(self):
        self.assertEqual(
            tokens("# а\r\n1\r\n"),
            [
                ("COMMENT", "# а"),
                ("NEWLINE", "\n"),
                ("INT", 1),
                ("NEWLINE", "\n"),
            ],
        )


class NameTest(unittest.TestCase):
    def test_underscore_and_digits(self):
        self.assertEqual(
            tokens("_х1 a_b"), [("IDENTIFIER", "_х1"), ("IDENTIFIER", "a_b")]
        )


class StringTest(unittest.TestCase):
    def test_escapes(self):
        self.assertEqual(
            tokens(r'''"а\nб\tв\"г\\n # ;"'''), [("STRING", 'а\nб\tв"г\\n # ;')]
        )

    def assert_error(self, source, line, column, details):
        error = Lexer("<тест>", source).make_tokens()[1]
        self.assertIsNotNone(error)
        start = error.pos_start
        self.assertEqual((start.ln + 1, start.col + 1), (line, column))
        self.assertIn(details, error.as_string())
        self.assertEqual(error.pos_end.ln, start.ln)

    def test_unclosed(self):
        for source in ('1\n  "а', '1\n  "а\n"', '1\n  "а\r\n"', '1\n  "а\\', '1\n  "а\\\n"'):
            with self.subTest(source=source):
                self.assert_error(source, 2, 3, "рядок не закрито")

    def test_unknown_escape(self):
        self.assert_error(r'"а\qб"', 1, 3, r"невідоме екранування '\q'")

    def test_reported_by_the_command(self):
        result = basil(stdin='"а\n1\n')
        self.assertIn("рядок не закрито", result.stderr)
        self.assertIn("1\n", result.stdout)


class ContinueTest(unittest.TestCase):
    def test_skips_the_rest_of_both_loops(self):
        source = """
ДЛЯ і = 0 ДО 3 ТОДІ
    ЯКЩО і == 1 ТОДІ ПРОДОВЖИТИ
    ДРУК(і)
КІНЕЦЬ
ЗМІННА х = 0
ПОКИ х < 3 ТОДІ
    ЗМІННА х = х + 1
    ЯКЩО х == 2 ТОДІ
        ПРОДОВЖИТИ
    КІНЕЦЬ
    ДРУК(х)
КІНЕЦЬ
"""
        output = io.StringIO()
        with redirect_stdout(output):
            error = Interpreter().run_source("<тест>", source)
        self.assertIsNone(error)
        self.assertEqual(output.getvalue(), "0\n2\n1\n3\n")


if __name__ == "__main__":
    unittest.main()
