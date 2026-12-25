import tempfile
import unittest
from pathlib import Path

from .test_cli import basil


class ErrorTestCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name, "програма.basil")

    def run_program(self, source, stdin=""):
        self.path.write_text(source, encoding="utf-8")
        result = basil(str(self.path), stdin=stdin)
        self.assertNotIn("Traceback (most recent call last)", result.stderr)
        return result

    def assert_fails(self, source, details, stdin=""):
        # The code is checked too: a crash of Python itself prints no traceback.
        result = self.run_program(source, stdin)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(details, result.stderr)
        return result.stderr

    def assert_prints(self, source, *lines):
        result = self.run_program(source)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual(result.stdout.splitlines(), list(lines))


class OperatorTest(ErrorTestCase):
    def test_wrong_types(self):
        values = ("1", "1.5", '"а"', "[1]", "НІЧОГО", "ДРУКУЙ")
        numbers = {("1", "1"), ("1", "1.5"), ("1.5", "1"), ("1.5", "1.5")}
        lists = {("[1]", value) for value in values}
        strings = {('"а"', '"а"')}
        allowed = {
            "+": numbers | strings | lists,
            "-": numbers,
            "*": numbers | {("1", '"а"'), ('"а"', "1")},
            "/": numbers,
            "%": numbers,
            "^": numbers,
            **dict.fromkeys(("<", ">", "<=", ">="), numbers | strings),
        }
        for op, pairs in allowed.items():
            for left in values:
                for right in values:
                    if (left, right) not in pairs:
                        with self.subTest(f"{left} {op} {right}"):
                            self.assert_fails(f"{left} {op} {right}", "Невірний оператор")

    def test_wrong_types_of_signs(self):
        for value in ('"а"', "[1]", "НІЧОГО", "ДРУКУЙ"):
            for sign in "+-":
                with self.subTest(sign + value):
                    self.assert_fails(sign + value, "Невірний оператор")

    def test_calling_what_is_not_a_function(self):
        for value in ("1", '"а"', "[1]", "НІЧОГО"):
            with self.subTest(value):
                self.assert_fails(f"ЗМІННА х = {value}\nх()", "Невірний оператор")

    def test_division_by_zero(self):
        for source in ("1 / 0", "1 % 0", "1.5 / 0.0", "1 % НЕПРАВДА"):
            with self.subTest(source):
                self.assert_fails(source, "Ділення на нуль")

    def test_powers_without_a_value(self):
        for source in ("0 ^ -1", "0.0 ^ -0.5"):
            with self.subTest(source):
                self.assert_fails(source, "Нуль не можна підносити")
        self.assert_fails("(-8) ^ 0.5", "до дробового степеня")
        self.assert_prints("ДРУКУЙ(0 ^ 0)\nДРУКУЙ((-2) ^ -1)", "1", "-0.5")

    def test_overflow(self):
        for source in (
            "10.0 ^ 1000",
            "10 ^ 400 + 0.5",
            "10 ^ 400 - 0.5",
            "10 ^ 400 * 0.5",
            "10 ^ 400 / 2",
            "10 ^ 400 % 0.5",
            '"а" * 10 ^ 30',
            '10 ^ 30 * "а"',
        ):
            with self.subTest(source):
                stderr = self.assert_fails(source, "Число надто велике")
                self.assertIn("рядок 1", stderr)

    def test_too_much_memory(self):
        self.assert_fails('"а" * 10 ^ 18', "Недостатньо пам'яті")

    def test_long_integers(self):
        digits = "1" + "0" * 5000
        self.assert_prints(f"ДРУКУЙ(10 ^ 5000)\nДРУКУЙ({digits})", digits, digits)

    def test_loop_bounds_that_are_not_numbers(self):
        for value in ('"а"', "[1]", "НІЧОГО", "ДРУКУЙ"):
            for header in (f"{value} ДО 3", f"0 ДО {value}", f"0 ДО 3 КРОК {value}"):
                with self.subTest(header):
                    source = f"ДЛЯ і = {header} ТОДІ і"
                    self.assert_fails(source, "мають бути числами")

    def test_a_range_too_large_for_a_fraction(self):
        source = "ДЛЯ і = 10 ^ 400 ДО 10 ^ 401 КРОК 0.5 ТОДІ і"
        self.assert_fails(source, "Число надто велике")


if __name__ == "__main__":
    unittest.main()
