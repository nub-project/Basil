import io
import unittest
from contextlib import redirect_stdout

from src.basil.interpreter import Interpreter, parse

from .test_cli import basil


class SyntaxErrorTestCase(unittest.TestCase):
    def assert_error(self, source, line, column, details):
        error = parse("<тест>", source)[1]
        self.assertIsNotNone(error, source)
        start = error.pos_start
        self.assertEqual(
            (error.details, start.ln + 1, start.col + 1), (details, line, column)
        )

    def assert_parses(self, *sources):
        for source in sources:
            with self.subTest(source=source):
                error = parse("<тест>", source)[1]
                self.assertIsNone(error, error and error.as_string())


class RealErrorTest(SyntaxErrorTestCase):
    def test_in_a_later_statement(self):
        self.assert_error("1\n2 +\n3", 2, 4, "Очікується вираз, а не кінець рядка")

    def test_in_the_middle_of_a_block(self):
        source = "ПОКИ 1 ТОДІ\n    1\n    ДРУК(2\nКІНЕЦЬ"
        self.assert_error(source, 3, 11, "Очікується ',' або ')', а не кінець рядка")

    def test_after_return(self):
        source = "ФУНКЦІЯ ф()\n    ПОВЕРНУТИ )\nКІНЕЦЬ"
        self.assert_error(source, 2, 15, "Очікується вираз, а не ')'")

    def test_common_mistakes(self):
        cases = (
            ("ЯКЩО 1 ДРУК(1)", 1, 8, "Очікується 'ТОДІ', а не 'ДРУК'"),
            ("(1 + 2", 1, 7, "Очікується ')', а не кінець програми"),
            ("[1, 2", 1, 6, "Очікується ',' або ']', а не кінець програми"),
            ("ЗМІННА 5 = 1", 1, 8, "Очікується ім'я, а не '5'"),
            ("ЗМІННА х 1", 1, 10, "Очікується '=', а не '1'"),
            ("ДЛЯ і = 0 1 ТОДІ і", 1, 11, "Очікується 'ДО', а не '1'"),
            ("ФУНКЦІЯ ф(а,) -> 1", 1, 13, "Очікується ім'я, а не ')'"),
            ("ФУНКЦІЯ ф() 1", 1, 13, "Очікується '->' або новий рядок, а не '1'"),
            ("1 2", 1, 3, "Очікується новий рядок або ';', а не '2'"),
            ('ДРУК("а" "\\n")', 1, 10, """Очікується ',' або ')', а не '"\\n"'"""),
        )
        for source, line, column, details in cases:
            with self.subTest(source=source):
                self.assert_error(source, line, column, details)


class StatementTest(SyntaxErrorTestCase):
    def test_conditions_and_loops_have_no_value(self):
        for keyword, source in (
            ("ЯКЩО", "ЗМІННА х = ЯКЩО 1 ТОДІ 2"),
            ("ДЛЯ", "ЗМІННА х = ДЛЯ і = 0 ДО 2 ТОДІ і"),
            ("ПОКИ", "ЗМІННА х = ПОКИ 0 ТОДІ 1"),
        ):
            with self.subTest(keyword):
                details = f"'{keyword}' є оператором і не має значення"
                self.assert_error(source, 1, 12, details)


class CallTest(unittest.TestCase):
    def test_calls_chain(self):
        source = """
ФУНКЦІЯ зовнішня()
    ПОВЕРНУТИ ФУНКЦІЯ(а) -> ФУНКЦІЯ() -> 7
КІНЕЦЬ
ДРУК(зовнішня()(1)())
"""
        output = io.StringIO()
        with redirect_stdout(output):
            error = Interpreter().run_source("<тест>", source)
        self.assertIsNone(error, error and error.as_string())
        self.assertEqual(output.getvalue(), "7\n")


class ContextTest(SyntaxErrorTestCase):
    def test_loop_words_outside_a_loop(self):
        for word in ("ЗУПИНИТИ", "ПРОДОВЖИТИ"):
            details = f"'{word}' можна писати лише в циклі"
            with self.subTest(word):
                self.assert_error(f"1\n  {word}", 2, 3, details)
                self.assert_error(f"ЯКЩО 1 ТОДІ {word}", 1, 13, details)
                source = f"ПОКИ 1 ТОДІ\n ФУНКЦІЯ ф()\n  {word}\n КІНЕЦЬ\nКІНЕЦЬ"
                self.assert_error(source, 3, 3, details)
                self.assert_error(f"ПОКИ 0 ТОДІ 1\n{word}", 2, 1, details)

    def test_return_outside_a_function(self):
        details = "'ПОВЕРНУТИ' можна писати лише у функції"
        self.assert_error("ПОВЕРНУТИ 0", 1, 1, details)
        self.assert_error("ПОКИ 1 ТОДІ\n    ПОВЕРНУТИ\nКІНЕЦЬ", 2, 5, details)
        self.assert_error("ФУНКЦІЯ ф()\nКІНЕЦЬ\nПОВЕРНУТИ", 3, 1, details)

    def test_inside_their_places(self):
        self.assert_parses(
            "ПОКИ 1 ТОДІ ЗУПИНИТИ",
            "ДЛЯ і = 0 ДО 2 ТОДІ\n ЯКЩО і ТОДІ ПРОДОВЖИТИ\nКІНЕЦЬ",
            "ФУНКЦІЯ ф()\n ПОКИ 1 ТОДІ\n  ПОВЕРНУТИ\n КІНЕЦЬ\n ПОВЕРНУТИ 1\nКІНЕЦЬ",
            "ПОКИ 1 ТОДІ\n ЗМІННА ф = ФУНКЦІЯ() -> 1\n ЗУПИНИТИ\nКІНЕЦЬ",
        )


class BlockTest(SyntaxErrorTestCase):
    def test_unclosed_blocks_point_at_their_start(self):
        for keyword, header in (
            ("ЯКЩО", "ЯКЩО 1 ТОДІ"),
            ("ДЛЯ", "ДЛЯ і = 0 ДО 1 ТОДІ"),
            ("ПОКИ", "ПОКИ 1 ТОДІ"),
            ("ФУНКЦІЯ", "ФУНКЦІЯ ф()"),
        ):
            for rest in ("", "\n", "\n    1\n", "; 1"):
                with self.subTest(header=header, rest=rest):
                    details = f"Блок '{keyword}' не закрито: очікується 'КІНЕЦЬ'"
                    self.assert_error("1\n" + header + rest, 2, 1, details)

    def test_unclosed_branches(self):
        details = "Блок 'ЯКЩО' не закрито: очікується 'КІНЕЦЬ'"
        for source in (
            "ЯКЩО 1 ТОДІ\n 1\nІНАКШЕ",
            "ЯКЩО 1 ТОДІ\n 1\nІНАКШЕ_ЯКЩО 2 ТОДІ 2\n",
            "ЯКЩО 1 ТОДІ 1 ІНАКШЕ_ЯКЩО 2 ТОДІ\n 2\n",
            "ЯКЩО 1 ТОДІ 1 ІНАКШЕ\n 2\n",
        ):
            with self.subTest(source=source):
                self.assert_error(source, 1, 1, details)

    def test_a_statement_instead_of_the_end(self):
        source = "ЯКЩО 1 ТОДІ\n 1\nІНАКШЕ_ЯКЩО 2 ТОДІ 2\n3\nКІНЕЦЬ"
        self.assert_error(source, 4, 1, "Очікується 'КІНЕЦЬ', а не '3'")

    def test_else_inside_a_loop(self):
        source = "ПОКИ 1 ТОДІ\n 1\nІНАКШЕ 2"
        self.assert_error(source, 3, 1, "Очікується 'КІНЕЦЬ', а не 'ІНАКШЕ'")

    def test_stray_words(self):
        self.assert_error("1\nКІНЕЦЬ", 2, 1, "'КІНЕЦЬ' без відкритого блоку")
        self.assert_error(
            "ЯКЩО 1 ТОДІ 1\nІНАКШЕ 2", 2, 1, "'ІНАКШЕ' без відповідного 'ЯКЩО'"
        )
        self.assert_error(
            "ЯКЩО 1 ТОДІ\n 1\nІНАКШЕ 2\nКІНЕЦЬ",
            4,
            1,
            "'КІНЕЦЬ' без відкритого блоку",
        )

    def test_valid_forms(self):
        self.assert_parses(
            "",
            "ЯКЩО 1 ТОДІ 1",
            "ЯКЩО 1 ТОДІ 1 ІНАКШЕ_ЯКЩО 2 ТОДІ 2 ІНАКШЕ 3\n4",
            "ЯКЩО 1 ТОДІ; 1; КІНЕЦЬ",
            "ЯКЩО 1 ТОДІ\n 1\nІНАКШЕ 2\n3",
            "ЯКЩО 1 ТОДІ\n 1\nІНАКШЕ_ЯКЩО 2 ТОДІ 2\nКІНЕЦЬ",
            "ЯКЩО 1 ТОДІ\n 1\nІНАКШЕ_ЯКЩО 2 ТОДІ 2\nІНАКШЕ\n 3\nКІНЕЦЬ",
            "ДЛЯ і = 0 ДО 2 ТОДІ і",
            "ПОКИ 0 ТОДІ\nКІНЕЦЬ",
        )


class InteractiveTest(unittest.TestCase):
    def session(self, *lines):
        result = basil(stdin="".join(line + "\n" for line in lines))
        self.assertEqual(result.returncode, 0, result.stderr)
        stdout = result.stdout.replace("БАЗА >> ", "").replace("... ", "")
        return stdout, result.stderr

    def test_an_unclosed_block_continues(self):
        lines = (
            "ФУНКЦІЯ ф()",
            "    ЯКЩО 1 ТОДІ",
            "",
            '        ПОВЕРНУТИ "ВИХІД"',
            "    КІНЕЦЬ",
            "КІНЕЦЬ",
            "ф()",
        )
        self.assertEqual(self.session(*lines), ('"ВИХІД"\n\n', ""))

    def test_commands_are_names_inside_a_block(self):
        stdout, stderr = self.session("ПОКИ 0 ТОДІ", "ВИХІД", "КІНЕЦЬ", "1")
        self.assertEqual((stdout, stderr), ("1\n\n", ""))

    def test_an_error_drops_the_block(self):
        stdout, stderr = self.session("ПОКИ 1 ТОДІ", "    )", "7")
        self.assertEqual(stdout, "7\n\n")
        self.assertIn("рядок 2", stderr)
        self.assertIn("Очікується вираз, а не ')'", stderr)

    def test_end_of_input_inside_a_block(self):
        stdout, stderr = self.session("ПОКИ 1 ТОДІ", "1")
        self.assertEqual(stdout, "\n")
        self.assertIn("Блок 'ПОКИ' не закрито", stderr)


if __name__ == "__main__":
    unittest.main()
