import unittest

from src.basil.interpreter import parse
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


if __name__ == "__main__":
    unittest.main()
